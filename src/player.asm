; ASCII movie player for the Commodore 128, 80-column VDC screen, 2 MHz
; 64tass:  64tass -a --cbm-prg -o player.prg player.asm      (stream format: tools/asciipack.py)
;
; Memory while playing (bottom 16K is common RAM, so no code is ever switched away):
;   $1C01-$37FF code and start screen    $3800-$3FFF draw list
;   bank 0 $4000-$CFFF  history of decoded frames
;   bank 0 $E000-$FDFF  sound bank, loaded before the first frame
;   bank 1 $4000-$CFFF  36K ring buffer filled from disk
; Interrupts stay off. CIA2 timers A+B count 1/60 s ticks, so no tick is ever lost.

        .cpu "6502"

VDCA    = $d600
VDCD    = $d601
LIST    = $3800         ; at most 4 bytes for every 10 cells
HOLD    = 150           ; ticks the start screen stays once the film is loaded
DARK    = 90            ; ticks of darkness before the first frame
BANK    = $e000         ; sound table: voice, address (3 bytes each), then programs
BANKMAX = $1e00
RING    = $40           ; first page of ring and history
RINGEND = $d0
FILLMIN = 12            ; space runs at least this long use the VDC block fill
TOC     = $4000         ; the file CONTENTS, while a film is being chosen
MANY    = $fe           ; in place of the start screen's text: several films, show the menu
KEYGO     = 14            ; keys in the menu
KEYEND   = 15
GAP     = 8             ; unchanged gaps up to this are redrawn: cheaper than a new address

BANK0   = $ff01         ; a write here selects bank 0 RAM + I/O (via $D501)
BANK1   = $ff02         ; a write here selects bank 1 RAM + I/O (via $D502)

zp      = $50           ; $50-$7F is BASIC work space: saved and restored
        .virtual zp
src     .word ?
dst     .word ?
prv     .word ?
cur     .word ?         ; start of slot being decoded
last    .word ?         ; start of previous slot
rem     .word ?
pos     .word ?
len     .byte ?
op      .byte ?
lp      .word ?         ; draw list pointer
sstart  .word ?         ; open span
send    .word ?
sopen   .byte ?
wr      .word ?         ; ring write pointer
rxstate .byte ?
rxleft  .byte ?
rxkind  .byte ?         ; status byte of the block being received
now     .word ?
due     .word ?
lasttb  .byte ?
dur     .byte ?
slot    .byte ?
cnt     .word ?
key     .byte ?, ?         ; key state; +1: first data byte was requested
tmp     .word ?
sndp    .word ?         ; sound program pointer
sndtb   .byte ?         ; timer tick up to which sound has run
zpend
        .endvirtual

RXSTAT  = 0             ; waiting for a block's status byte
RXCOUNT = 1             ; waiting for the last block's length
RXDATA  = 2
RXEND   = 3
RXERR   = 4

wait    .macro          ; wait until the VDC is ready
-       bit VDCA
        bpl -
        .endm

vset    .macro          ; VDC register \1 = A
        ldx #\1
        jsr vwrite
        .endm

        * = $1c01
        .word basend, 10
        .byte $9e
        .text "7181"
        .byte 0
basend  .word 0

start   jmp main        ; $1C0D
; statistics, also printed on exit
stats
frames  .word 0         ; frames shown
late    .word 0         ; shown 2 or more ticks late
dry     .word 0         ; times the ring buffer ran out
minbuf  .word 0         ; lowest ring fill (pages) seen
maxdec  .word 0         ; slowest decode, microseconds
maxdraw .word 0         ; slowest screen update, microseconds
statend
header  .fill 16
width   = header+2
height  = header+3
size    = header+4
slots   = header+6
ticks   = header+7
colour  = header+8
looping = header+9
maxfrm  = header+10
banklen = header+12
chaps   = header+14       ; address of the chapter table
result  .byte 0
device  .byte 8
vdcold  .fill 38
zpsave  .fill zpend-zp
mmuold  .fill 4
vicold  .byte 0, 0
nmiold  .word 0

main    cld
        ldx #0
-       lda msgload,x
        beq +
        jsr $ffd2
        inx
        bne -
+       lda $ba
        cmp #8
        bcs +
        lda #8
+       sta device
        sei
        ldx #zpend-zp-1
-       lda zp,x
        sta zpsave,x
        dex
        bpl -
        jsr fresh
        jsr vdcsave
        jsr vdcmode
        jsr font
        lda introtx
        cmp #MANY
        bne +
        jmp menu                ; several films: choose one first
+       jsr intro
film    cli
        jsr opencmd
        bcc +
        lda #$80
        sta result
        jmp quit2
+       sei
        jsr hwinit
        jsr rxinit
        jsr rdhead
        bcs quit
        lda looping
        and #2
        sta clkon
        jsr curtain
        bcs ended               ; stopped, or a chapter was chosen
again   jsr movie
ended   bcc +
        lda jumpf
        beq quit                ; stopped or failed
        jsr hwrestore           ; a chapter: stop the drive, start again at that file
        cli
        jsr closecmd
        jsr opencmd
        bcs quit2
        sei
        jsr hwinit
        jsr rxinit
        jsr jmovie
        jmp ended
+
        lda looping             ; bit 0 loop, bit 1 clock on at start
        and #1
        beq quit
        jsr hwrestore
        cli
        jsr closecmd
        jsr opencmd
        bcs quit2
        sei
        jsr hwinit
        jsr rxinit
        jsr rdhead
        bcs quit
        jsr vclear
        jmp again

quit    jsr hwrestore
        cli
        jsr closecmd
quit2   lda introtx             ; several films: back to the menu, unless something failed
        cmp #MANY
        bne leave
        lda result
        bne leave
        jmp menu
leave   sei
        jsr vdcrestore
        ldx #zpend-zp-1
-       lda zpsave,x
        sta zp,x
        dex
        bpl -
        cli
        lda result
        beq +
        bmi nodrive
        ldx #msgerr-msgs
        jmp print
+       ldy #0          ; print statistics
-       ldx msgidx,y
        jsr print
        tya
        pha
        asl
        tay
        ldx stats,y
        lda stats+1,y
        jsr $8e32       ; BASIC: print A/X as decimal
        pla
        tay
        iny
        cpy #6
        bne -
        lda #13
        jmp $ffd2
nodrive ldx #msgslow-msgs
print   lda msgs,x
        beq +
        jsr $ffd2
        inx
        bne print
+       rts

; a clean start for a film; the start screen is 80 x 25, white
fresh   ldx #statend-stats-1
        lda #0
        sta result
        sta jumpf
        sta jact
        sta playing
        sta clkseen
        sta clkdirt
-       sta stats,x
        dex
        bpl -
        lda #$ff
        sta minbuf
        lda #80
        sta width
        lda #25
        sta height
        lda #$f0
        sta colour
        sta early
        rts

msgload .byte 13
        .text "loading movie..."
        .byte 13, 0
msgs
msgerr  .byte 13
        .text "cannot read 'movie'"
        .byte 13, 0
msgslow .byte 13
        .text "needs a 1571 or 1581"
        .byte 13, 0
m0      .byte 13
        .text "frames "
        .byte 0
m1      .text " late "
        .byte 0
m2      .text " dry "
        .byte 0
m3      .text " minbuf "
        .byte 0
m4      .byte 13
        .text "max us: decode "
        .byte 0
m5      .text " draw "
        .byte 0
msgidx  .byte m0-msgs, m1-msgs, m2-msgs, m3-msgs, m4-msgs, m5-msgs

; read header and sound bank; C=1 on error
rdhead  lda #0
        ldy #1
        jsr need
        bcs rdout
        ldx #0
-       jsr getbyte
        sta header,x
        inx
        cpx #16
        bne -
        lda header
        cmp #$41                ; ASCII 'AM'
        bne rdbad
        lda header+1
        cmp #$4d
        bne rdbad
        lda banklen+1
        cmp #>BANKMAX+1
        bcs rdbad
        lda #0
        ldy #>BANKMAX+$100
        jsr need
        bcs rdout
        lda #<BANK
        sta dst
        lda #>BANK
        sta dst+1
        ldy #0
-       lda dst                 ; until dst = BANK + banklen (BANK is page aligned)
        cmp banklen
        bne +
        lda dst+1
        sbc #>BANK
        cmp banklen+1
        beq rdok
+       jsr getbyte
        sta (dst),y
        inc dst
        bne -
        inc dst+1
        bne -
rdok    clc
rdout   rts
rdbad   lda #RXERR
        sta result
        sec
        rts

; ---------------------------------------------------------------- start screen
; lines of text: VDC address (high, low), characters, 0. A high byte of $80 or more ends it.
intro   lda #<introtx
        sta sndp
        lda #>introtx
        sta sndp+1
iline   jsr sfetch
        tax
        bmi idone
        #vset 18
        jsr sfetch
        #vset 19
ichar   jsr sfetch
        tax
        beq iline
        ldx #31
        jsr vwrite
        jmp ichar
idone   rts

; ---------------------------------------------------------------- menu
; File CONTENTS, loaded at TOC: number of films, screen address of the first line's marker (high, low),
; address of each film's start screen (low, high), then the text of the menu, then those start screens.
; Film n is in the file MOVIE x, its chapters in CHAPTER nn x, with x = A, B, C...
menu    sei
        jsr fresh
        jsr vdcmode
        inc inmenu
        cli
        jsr opencmd
        dec inmenu
        bcc +
        lda #$80
        sta result
        jmp leave
+       sei
        jsr hwinit
        jsr rxinit
        lda #<TOC
        sta dst
        lda #>TOC
        sta dst+1
mload   lda #1
        ldy #0
        jsr need
        bcs mleave              ; STOP or an error
        jsr used
        bne +
        cpx #0
        beq mloaded
+       jsr getbyte
        ldy #0
        sta (dst),y
        inc dst
        bne mload
        inc dst+1
        bne mload
mleave  jsr hwrestore
        cli
        jsr closecmd
        jmp leave
mloaded lda TOC
        asl
        adc #<TOC+3
        sta sndp
        lda #>TOC
        adc #0
        sta sndp+1
        jsr iline
        lda #$80                ; first every key must be up
        sta mold
        lda #">"
        jsr mmark
mwaitk  lda $dd06               ; look once per tick
-       cmp $dd06
        beq -
        jsr mscan
mgot    cmp mold                ; (tests put a key in A here)
        beq mwaitk
        ldx mold
        bpl +
        cpx #$80
        bne +
        cmp #$ff
        bne mwaitk
+       sta mold
        cmp #$ff
        beq mwaitk
        cmp #KEYEND
        beq mleave
        cmp #KEYGO
        beq mchosen
        cmp #10
        bcs +
        sbc #0                  ; C=0: digit - 1
        bmi mwaitk
        cmp TOC
        bcs mwaitk
        pha
        lda #" "
        jsr mmark
        pla
        sta msel
        lda #">"
        jsr mmark
        jmp mchosen
+       lsr                     ; even: up, odd: down
        php
        lda #" "
        jsr mmark
        ldx msel
        plp
        bcs mdown
        dex
        bpl mset
        ldx TOC
        dex
        bpl mset
mdown   inx
        cpx TOC
        bcc mset
        ldx #0
mset    stx msel
        lda #">"
        jsr mmark
        jmp mwaitk

mchosen lda $dd06               ; wait until the key is up: SPACE would skip the start screen
-       cmp $dd06
        beq -
        jsr mscan
        cmp #$ff
        bne mchosen
        jsr hwrestore
        cli
        jsr closecmd
        sei
        lda #$f0
        sta early
        jsr vclear
        lda msel
        clc
        adc #$41
        sta cmdfilm+1
        sta cmdcfilm+1
        lda #$20
        sta cmdfilm
        sta cmdcfilm
        lda msel
        asl
        tax
        lda TOC+3,x
        sta sndp
        lda TOC+4,x
        sta sndp+1
        jsr iline
        jmp film

mmark   pha                     ; A = marker for line msel
        lda TOC+1
        sta tmp+1
        lda TOC+2
        ldx msel
-       dex
        bmi +
        clc
        adc #80
        bcc -
        inc tmp+1
        bne -
+       pha
        lda tmp+1
        #vset 18
        pla
        #vset 19
        pla
        #vset 31
        rts

; key in A: digit, 10/12 up or left, 11/13 down or right, KEYGO, KEYEND, $FF none
mscan   jsr dscan
        cmp #$ff
        bne mout
        ldy #6
-       lda mcol,y
        sta $dc00
        lda mext,y
        sta $d02f
        lda $dc01
        and mmask,y
        beq +
        dey
        bpl -
+       lda #$ff
        sta $d02f
        tya
        bmi mnone
        bne +                   ; 0: the CRSR up/down key, SHIFT turns it round
        jsr shifted
        lda #13
        bcc mnone
        lda #12
        bne mnone
+       lda mcode,y
mnone   ldx #$7f
        stx $dc00
mout    rts
;             CRSR SPACE RETURN STOP ENTER  up  down
mcol    .byte $fe, $7f,  $fe,   $7f, $ff,  $ff, $ff
mext    .byte $ff, $ff,  $ff,   $ff, $fd,  $fb, $fb
mmask   .byte $80, $10,  $02,   $80, $10,  $08, $10
mcode   .byte 13,  KEYGO,  KEYGO,   KEYEND, KEYGO, 12, 13
mold    .byte 0
msel    .byte 0
inmenu  .byte 0

; fill the buffer, leave time to read, then go dark. C=1: STOP, an error or a chapter key
curtain ldy #$40
        jsr fillup
        bcs cout
        lda $dd06
        sta lasttb
        lda #0
        sta now
        sta now+1
cwait   jsr pump
        jsr gettime
        lda rxstate
        cmp #RXERR
        beq cerr
        jsr digits              ; a chapter at once
        bcs cdark
        lda $dc01
        bpl cstop
        and early
        and #$10
        beq cspace
        lda now
        cmp #<HOLD
        lda now+1
        sbc #>HOLD
        bcc cwait
        bcs cdark0
cspace  sta key                 ; A = 0: this press does not pause the film
cdark0  clc
cdark   php
        jsr vclear
        jsr vdcmode             ; the film's own screen size
        plp
        bcs cout
        lda #0
        sta now
        sta now+1
-       jsr pump
        jsr gettime
        lda now
        cmp #DARK
        bcc -
        clc
cout    rts
cerr    sta result
cstop   sec
        rts
early   .byte $f0               ; 0: SPACE was pressed while loading

; ---------------------------------------------------------------- movie loop
fillup  lda #0                  ; fill Y pages of the ring first
        sta playing
        jmp need

; start at the chapter whose table entry is at jent
jmovie  lda #0
        sta jumpf
        ldy #$0c                ; enough for the chapter's card: the wait is short
        jsr fillup
        bcc +
        rts
+       lda jent
        sta src
        lda jent+1
        sta src+1
        ldy #1
        lda (src),y             ; the chapter starts inside its first disk block
        tax
        beq +
-       jsr getbyte
        dex
        bne -
+       iny
        lda (src),y
        sta slot
        iny
        lda (src),y
        sta last
        iny
        lda (src),y
        sta last+1
        iny
        lda (src),y
        sta frames
        iny
        lda (src),y
        sta frames+1
        iny
        ldx #0                  ; clock: minutes, seconds
-       lda (src),y
        pha
        lsr
        lsr
        lsr
        lsr
        ora #$30
        sta clock,x
        inx
        pla
        and #$0f
        ora #$30
        sta clock,x
        inx
        inx
        iny
        cpx #6
        bne -
        lda (src),y
        sta clkt
        sec
        ror clkdirt
jstarted                        ; (tests break here)
        jmp mstart

; returns C=0 at the end of the movie, C=1 when stopped or failed
movie   lda #$20                ; history starts as spaces, like the screen
        ldx #RING
        stx dst+1
        ldy #0
        sty dst
-       sta (dst),y
        iny
        bne -
        inc dst+1
        ldx dst+1
        cpx #RINGEND
        bne -
        sty last
        sty slot
        lda #RING
        sta last+1
        ldy #$40
        jsr fillup
        bcc +
        rts
+       jsr clkinit
mstart  lda $dd06
        sta lasttb
        jsr gettime
        lda now                 ; first frame: leave time to unpack it
        clc
        adc #8
        sta due
        lda now+1
        adc #0
        sta due+1

        jsr sndinit
mloop   lda maxfrm              ; whole next frame in memory? (+1 for the end mark)
        clc
        adc #2
        tax
        lda maxfrm+1
        adc #1                  ; rounded up to pages
        tay
        txa
        jsr need
        bcc +
        rts
+        jsr getbyte
        sta dur
        cmp #0
        beq mend
        jsr usstart
        jsr decode
        ldx #maxdec-stats
        jsr usstop
mwait   jsr sndpoll
        jsr pump
        jsr keys
        bcs mstop
        jsr isdue
        jsr clkshow             ; keeps C
        bcc mwait
        lda tmp                 ; ticks past the due time
        cmp #2
        bcc +
        inc late
        bne +
        inc late+1
+       jsr sndcues
        jsr usstart
        jsr draw
        lda cur
        sta last
        lda cur+1
        sta last+1
        sec                     ; the frame may have covered the clock
        ror clkdirt
        jsr clkshow
        ldx #maxdraw-stats
        jsr usstop
        lda #$ff
        sta playing
        inc frames
        bne +
        inc frames+1
shown                           ; (tests break here)
+       jsr advdue
        jmp mloop

mend    jsr sndpoll
        jsr pump                ; hold the last frame for its time
        jsr keys
        bcs mstop
        jsr isdue
        jsr clkshow
        bcc mend
        clc
        rts
mstop   sec
        rts

; due += dur * ticks; if we are more than 1/4 s behind, start afresh from now
advdue  lda tmp
        cmp #15
        lda tmp+1
        sbc #0
        bcc +
        lda now
        sta due
        lda now+1
        sta due+1
+       ldx ticks
-       lda due
        clc
        adc dur
        sta due
        bcc +
        inc due+1
+       dex
        bne -
        rts

gettime lda lasttb              ; timer B counts down
        ldx $dd06
        stx lasttb
        sec
        sbc lasttb
        beq +
        pha
        jsr clktick
        pla
        clc
        adc now
        sta now
        bcc +
        inc now+1
+       rts

isdue   jsr gettime             ; C=1 and tmp = now-due when it is time
        lda now
        sec
        sbc due
        sta tmp
        lda now+1
        sbc due+1
        sta tmp+1
        bmi +
        sec
        rts
+       clc
        rts

; number keys, top row or keypad: one or two digits choose a chapter.
; cursor left and right: previous and next chapter, further with more presses. C=1: jump
digits  lda now                 ; look once per tick
        cmp jscan
        bne +
        clc
        rts
+       sta jscan
        jsr dscan
        jmp dgot
; key in A: digit, 10 left, 11 right, $FF none
dscan   ldy #22
-       lda dcol,y
        sta $dc00
        lda dext,y
        sta $d02f
        lda $dc01
        and dmask,y
        beq +
        dey
        bpl -
+       cpy #22                 ; the CRSR key: SHIFT turns it round
        bne +
        dey
        jsr shifted
        bcc +
        dey
+       lda #$7f
        sta $dc00
        ldx #$ff
        stx $d02f
        tya
        bmi +                   ; none: $FF
        cmp #10
        bcc +
        sbc #10
+       rts
shifted lda #$fd                ; C=1: a SHIFT key is down
        sta $dc00
        lda $dc01
        bpl +
        lda #$bf
        sta $dc00
        lda $dc01
        and #$10
        beq +
        clc
        rts
+       sec
        rts
dgot    cmp jkey                ; (tests put a digit in A here)
        beq dtime
        ldx jkey
        sta jkey
        cmp #$ff
        beq dtime
        cmp #10
        bcc dpress
        cpx #$ff                ; SHIFT let go before CRSR is not a new press
        beq dpress
        cpx #10
        bcc dpress
dtime   lda jact                ; one digit waits a moment for a second one
        beq dno
        lda now
        sec
        sbc jdue
        bmi dno
        bpl dgo
dpress  cmp #10
        bcc +
        jmp darrow
+       tax
        ora #$30
        ldy jact
        dey
        beq dsecond
        stx jnum
        sta jtext+4
        lda #$20
        sta jtext+3
        lda #1
        sta jact
        sec
        ror clkdirt
        lda now
        clc
        adc #50
        sta jdue
        jsr jfirst              ; could a second digit follow?
        ldy #0
-       lda (src),y
        cmp #$ff
        beq dgo                 ; no
        cmp tmp
        bcs dno
        jsr jnext
        jmp -
dno     clc
        rts
dsecond sta jtext+4
        lda jnum
        ora #$30
        sta jtext+3
        lda jnum
        asl
        asl
        adc jnum
        asl
        stx jnum
        adc jnum
        sta jnum
dgo     jsr jfirst
        ldy #0
-       lda (src),y
        cmp #$ff
        beq djump               ; no such chapter
        cmp jnum
        beq +
        jsr jnext
        jmp -
+       lda src
        sta jent
        lda src+1
        sta jent+1
        inc jumpf
        lda jtext+4
        sta cmdnum+1
        lda jtext+3
        ora #$10                ; space becomes 0
        sta cmdnum
djump   sec
        ror clkdirt
        lda jumpf
        beq +
        jsr clkshow
        lda #0
        sta jact
        sec
        rts
+       sta jact
        clc
        rts
darrow  pha                     ; 10 left, 11 right
        jsr jfirst
        lda jact
        bne dseek
-       ldy #17                 ; from the chapter on show: the last that started
        lda (src),y
        sta tmp
        iny
        lda (src),y
        sta tmp+1
        ldy #12
        lda (src),y
        cmp #$ff
        beq dfrom
        lda tmp
        cmp frames
        lda tmp+1
        sbc frames+1
        bcs dfrom
        jsr jnext
        jmp -
dseek   ldy #0                  ; or from the number being chosen
        lda (src),y
        cmp #$ff
        beq dnone
        cmp jnum
        beq dfrom
        jsr jnext
        jmp dseek
dfrom   pla
        lsr
        bcs dright
        lda src
        cmp chaps
        bne +
        lda src+1
        cmp chaps+1
        beq dset
+       lda src
        sec
        sbc #12
        sta src
        bcs dset
        dec src+1
        bcc dset
dnone   pla
        clc
        rts
dright  ldy #12
        lda (src),y
        cmp #$ff
        beq +                   ; already the last one
        jsr jnext
dset    ldy #0
        lda (src),y
        sta jnum
        ldx #$30
-       cmp #10
        bcc dtens
        sbc #10
        inx
        bne -
dtens   ora #$30
        sta jtext+4
        cpx #$30
        bne dtens2
        ldx #$20
dtens2  stx jtext+3
        lda #2
        sta jact
        lda now
        clc
        adc #35
        sta jdue
        sec
        ror clkdirt
+       clc
        rts
jfirst  lda chaps               ; src = table, tmp = first digit * 10 (at least 1)
        sta src
        lda chaps+1
        sta src+1
        lda jnum
        asl
        asl
        adc jnum
        asl
        bne +
        lda #1
+       sta tmp
        rts
jnext   lda src
        clc
        adc #12
        sta src
        bcc +
        inc src+1
+       rts
;       digit    0   1   2   3   4   5   6   7   8   9: top row, then keypad; then left, right, CRSR
dcol    .byte $ef,$7f,$7f,$fd,$fd,$fb,$fb,$f7,$f7,$ef
        .fill 12, $ff
        .byte $fe
dext    .fill 10, $ff
        .byte $fb,$fe,$fe,$fd,$fe,$fe,$fd,$fe,$fe,$fd,$fb,$fb,$ff
dmask   .byte $08,$01,$08,$01,$08,$01,$08,$01,$08,$01
        .byte $02,$80,$10,$80,$20,$04,$20,$40,$02,$40,$20,$40,$04
jtext   .byte $43,$48,$20,$20,$20       ; "CH 12", shown in place of the clock
jact    .byte 0                 ; a number is being typed
jnum    .byte 0
jdue    .byte 0
jkey    .byte $ff
jscan   .byte 0
jumpf   .byte 0
jent    .word 0
playing .byte 0                 ; a frame has been shown since the last (re)start

keys    jsr digits
        bcc +
        rts
+       lda #$fb                ; T: clock on/off
        sta $dc00
        lda $dc01
        ldx #$7f
        stx $dc00
        and #$40
        cmp tkey
        sta tkey
        beq +
        tax
        bne +
        lda clkon
        eor #2
        sta clkon
        sec
        ror clkdirt
+
keys2   lda $dc01               ; row with STOP, SPACE
        cmp $dc01
        bne keys2
        tax
        and #$80
        beq kstop
        txa
        and #$10
        cmp key
        sta key
        beq knone
        tax
        bne knone               ; released
        jsr voldown             ; silence
-       jsr pump                ; paused: wait for release, then a new press
        lda $dc01
        and #$10
        beq -
-       jsr pump
        lda $dc01
        bpl kstop
        and #$10
        bne -
        sta key
        jsr volup
        lda $dd06
        sta sndtb
        sta lasttb              ; the pause never happened
knone   clc
        rts
kstop   sec
        rts

usstart lda #$ff
        sta $dc06
        sta $dc07
        lda #$19                ; one shot, load, start
        sta $dc0f
        rts
usstop  lda #$08
        sta $dc0f
        lda $dc06
        eor #$ff
        sta tmp
        lda $dc07
        eor #$ff
        sta tmp+1
        lda stats,x
        cmp tmp
        lda stats+1,x
        sbc tmp+1
        bcs +
        lda tmp
        sta stats,x
        lda tmp+1
        sta stats+1,x
+       rts

; ---------------------------------------------------------------- decoder
decode  lda last                ; next history slot
        clc
        adc size
        sta cur
        lda last+1
        adc size+1
        sta cur+1
        inc slot
        lda slot
        cmp slots
        bne +
        lda #0
        sta slot
        sta cur
        lda #RING
        sta cur+1
+       ldx #1
-       lda cur,x
        sta dst,x
        lda last,x
        sta prv,x
        lda size,x
        sta rem,x
        dex
        bpl -
        inx
        stx pos
        stx pos+1
        stx sopen
        stx lp
        lda #>LIST
        sta lp+1

dnext   jsr sndpoll
        lda rem
        ora rem+1
        bne +
        jsr flush
        ldy #3
        lda #$ff
        sta (lp),y              ; end of draw list
        rts
+       jsr getbyte
        cmp #$7f
        bcc dsame
        bne dother
-       lda rem+1               ; the rest is the same
        beq +
        lda #255
        jsr copysame
        jmp -
+       lda rem
        beq dnext
        jsr copysame
        jmp dnext
dsame   adc #1                  ; C=0
        jsr copysame
        jmp dnext

dother  sta op
        and #$1f
        cmp #$1f
        bne +
        jsr getbyte
        jmp dlen
+       adc #1                  ; C=0
dlen    sta len
        lda op
        and #$60
        beq dlit
        cmp #$20
        beq dfill
        cmp #$40
        beq dshift
        jsr getbyte             ; far copy
        sta src
        jsr getbyte
        sta src+1
        jmp dcopy
dshift  ldx #0
        jsr getbyte
        cmp #$80
        bcc +
        dex
+       clc
        adc prv
        sta src
        txa
        adc prv+1
        sta src+1
dcopy   jsr addspan
        jsr copy
        jmp dnext

dlit    lda len
        bne dlit2
        jsr getbyte             ; a literal of length 0 is a sound cue
        ldx cuen
        cpx #8
        bcs +
        sta cues,x
        inc cuen
+       jmp dnext
dlit2   jsr addspan
        ldy #0
-       jsr getbyte
        sta (dst),y
        iny
        cpy len
        bne -
        jsr advance
        jmp dnext

dfill   lda len
        cmp #FILLMIN
        bcs +
        jsr addspan
        jmp dfill2
+       jsr flush
        ldy #0
        lda pos
        sta (lp),y
        iny
        lda pos+1
        sta (lp),y
        iny
        lda len
        sta (lp),y
        iny
        lda #$80
        sta (lp),y
        jsr nextent
dfill2  lda #$20
        ldy len
-       dey
        sta (dst),y
        bne -
        jsr advance
        jmp dnext

copysame sta len                ; A = length
        lda prv
        sta src
        lda prv+1
        sta src+1
copy    ldy len
        dey
        beq +
-       lda (src),y
        sta (dst),y
        dey
        bne -
+       lda (src),y
        sta (dst),y
advance lda dst
        clc
        adc len
        sta dst
        bcc +
        inc dst+1
        clc
+       lda prv
        adc len
        sta prv
        bcc +
        inc prv+1
        clc
+       lda pos
        adc len
        sta pos
        bcc +
        inc pos+1
+       lda rem
        sec
        sbc len
        sta rem
        bcs +
        dec rem+1
+       rts

; add pos..pos+len to the draw list, joined with the open span when close enough
addspan lda sopen
        beq newspan
        lda pos
        sec
        sbc send
        tax
        lda pos+1
        sbc send+1
        bne +
        cpx #GAP+1
        bcc extend
+       jsr flush
newspan lda pos
        sta sstart
        lda pos+1
        sta sstart+1
        inc sopen
extend  lda pos
        clc
        adc len
        sta send
        lda pos+1
        adc #0
        sta send+1
        rts

flush   lda sopen
        beq +
        ldy #0
        sty sopen
        lda sstart
        sta (lp),y
        iny
        lda sstart+1
        sta (lp),y
        iny
        lda send
        sec
        sbc sstart
        sta (lp),y
        iny
        lda send+1
        sbc sstart+1
        sta (lp),y
nextent lda lp
        clc
        adc #4
        sta lp
        bcc +
        inc lp+1
+       rts

; ---------------------------------------------------------------- screen update
; The VDC shows exactly width x height cells with no gap between rows, so an
; offset in the frame is also the VDC address and spans run across row ends.
draw    lda #0
        sta lp
        lda #>LIST
        sta lp+1
dloop   jsr sndpoll
        ldy #3
        lda (lp),y
        cmp #$ff
        bne +
        rts
+       sta cnt+1
        dey
        lda (lp),y
        sta cnt
        ldx #18                 ; VDC update address
        stx VDCA
        dey
        lda (lp),y
        #wait
        sta VDCD
        inx
        stx VDCA
        clc                     ; and the same place in the history slot
        adc cur+1
        sta src+1
        dey
        lda (lp),y
        #wait
        sta VDCD
        clc
        adc cur
        sta src
        bcc +
        inc src+1
+       ldx #31                 ; data register: stays selected for the whole batch
        stx VDCA
        lda cnt+1
        bpl +
        jmp dfillv
+        lsr                     ; X = length / 8 (2000 / 8 fits)
        sta tmp
        lda cnt
        ror
        lsr tmp
        ror
        lsr tmp
        ror
        tax
        beq drest
dbatch  .for i := 0, i < 8, i += 1
        lda (src),y
        #wait
        sta VDCD
        iny
        .endfor
        bne +
        inc src+1
+       dex
        bne dbatch
drest   lda cnt
        and #7
        beq ddone
        tax
-       lda (src),y
        #wait
        sta VDCD
        iny
        dex
        bne -
ddone   jsr nextent
        jmp dloop
dfillv  lda #$20                ; one space, then let the VDC repeat it
        #wait
        sta VDCD
        lda #30
        sta VDCA
        ldx cnt
        dex
        #wait
        stx VDCD
        jmp ddone

; ---------------------------------------------------------------- clock
clkinit lda #0
        sta clkt
        ldx #4
-       lda clkzero,x
        sta clock,x
        dex
        bpl -
        sec
        ror clkdirt
        rts
clktick clc                     ; A = ticks passed
        adc clkt
-       cmp #60
        bcc clkdone
        sbc #60
        pha
        ldx #4
-       inc clock,x             ; seconds, then minutes, with carry
        lda clock,x
        cmp clklim,x
        bne +
        lda #$30
        sta clock,x
        dex
        cpx #2
        bne -
        dex
        bpl -
+       sec
        ror clkdirt
        pla
        jmp --
clkdone sta clkt
        rts
; draw the clock in the top right corner, or put the picture back; keeps C
clkshow bit clkdirt
        bmi +
        rts
+       php
        lda #0
        sta clkdirt
        lda clkon
        ora jact
        bne +
        lda clkseen             ; off: only once, to restore the picture
        beq clkout
+       lda clkon
        ora jact
        sta clkseen
        lda #0
        #vset 18
        lda width
        sec
        sbc #5
        tay
        #vset 19
        lda last
        sta src
        lda last+1
        sta src+1
        ldx #0
-       lda jact
        beq +
        lda jtext,x
        bne clkput
+       lda clkon
        beq +
        lda clock,x
        bne clkput
+       lda (src),y             ; picture cells of the frame on show
clkput  stx sval
        ldx #31
        jsr vwrite
        ldx sval
        iny
        inx
        cpx #5
        bne -
clkout  plp
        rts
clkzero .byte $30,$30,$3a,$30,$30
clklim  .byte $3a,$3a,0,$36,$3a
clock   .fill 5
clkt    .byte 0
clkon   .byte 0
clkseen .byte 0
clkdirt .byte 0
tkey    .byte $40

; ---------------------------------------------------------------- sound
; Four channels, each running a small program at 60 Hz. Channels 0-2 are the SID's voices.
; Channel 3 borrows voice 2: meanwhile channel 1 runs on silently, writing to unused registers. Called often from the decoder
; and the wait loops, so ticks stay even while frames are being unpacked.
; Program bytes: 0 end   1-$7F wait   $80-$88 command   $A0-$FF note (retriggers)
sndinit jsr sndoff
        lda $dd06
        sta sndtb
        lda #15
        sta volume
; volume from 0 to its value, and from there to 0, in small steps
volup   ldy #0
-       sty $d418
        jsr vstep
        cpy volume
        iny
        bcc -
        rts
voldown ldy volume
-       sty $d418
        jsr vstep
        dey
        bpl -
        rts
vstep   ldx #0                  ; about 0.6 ms
-       dex
        bne -
        rts
sndoff  jsr voldown
        ldx #24
        lda #0
-       sta $d400,x
        dex
        bpl -
        ldx #25
-       sta sctl,x
        dex
        bpl -
        ldx #3
-       sta vact,x
        dex
        bpl -
        sta giveb
        sta volume
        sta cuen
        lda #7
        sta voff+1
        rts

sndpoll lda sndtb
        cmp $dd06
        bne +
        rts
+       dec sndtb
        jsr sndtick
        jmp sndpoll

sndtick ldx #3
svoice  lda vact,x
        beq snext
        lda vfl,x
        clc
        adc vsl,x
        sta vfl,x
        lda vfh,x
        adc vsh,x
        sta vfh,x
        dec vwait,x
        bne +
        cpx #3
        bne svrun
        lda giveb
        beq svrun
        jsr giveback
        ldx #3
        bne snext
svrun   lda vpl,x
        sta sndp
        lda vph,x
        sta sndp+1
        jsr srun
+       jsr sfreq
snext   dex
        bpl svoice
        rts

sfreq   ldy voff,x
        lda vfl,x
        sta $d400,y
        lda vfh,x
        sta $d401,y
        rts

sfetch  ldy #0
        lda (sndp),y
        inc sndp
        bne +
        inc sndp+1
+       rts

srun    jsr sfetch
        tay
        beq send0
        bmi snotwt
        sta vwait,x
        lda sndp
        sta vpl,x
        lda sndp+1
        sta vph,x
        rts
send0   ldy voff,x
        cpx #3
        beq +
        sta vact,x
        lda vctl,x
        and #$fe
        jmp setctl
+       lda #1                  ; channel 3: fade first, give the voice back at the next tick
        sta giveb
        sta vwait+3
        jmp soften
giveback lda #0                 ; voice 2 is silent: back to channel 1
        sta giveb
        sta vact+3
        ldy #7
        sty voff+1
        lda vad+1
        sta $d405,y
        lda vsr+1
        sta $d406,y
        lda vpwl+1
        sta $d402,y
        lda vpwh+1
        sta $d403,y
        lda vctl+1
        and #$fe
        jmp setctl
snotwt  cmp #$a0
        bcc scmd
        sbc #$a0
        tay
        lda notelo,y
        sta vfl,x
        lda notehi,y
        sta vfh,x
        jsr sfreq
        lda vctl,x
        and #$fe
        sta $d404,y
        ora #1
        jsr setctl
        jmp srun
scmd    asl
        tay
        lda scmds+1,y
        pha
        lda scmds,y
        pha
        rts
scmds   .word cfreq-1, cslide-1, cctl-1, cenv-1, cpw-1, cloop-1, cend-1, cjump-1, creg-1
cfreq   jsr sfetch
        sta vfl,x
        jsr sfetch
        sta vfh,x
        jsr sfreq
        jmp srun
cslide  jsr sfetch
        sta vsl,x
        jsr sfetch
        sta vsh,x
        jmp srun
cctl    jsr sfetch
        sta vctl,x
        ldy voff,x
        jsr setctl
        jmp srun
setctl  sta $d404,y
        sta sctl,y
        rts
; let what a SID voice plays (Y = 0, 7, 14, or $19: none) fade in a few ms, its waveform still on: no click
soften  lda #0
        sta $d405,y
        sta $d406,y
        lda sctl,y
        and #$fe
        jmp setctl
cenv    jsr sfetch
        ldy voff,x
        sta $d405,y
        sta vad,x
        jsr sfetch
        ldy voff,x
        sta $d406,y
        sta vsr,x
        jmp srun
cpw     jsr sfetch
        ldy voff,x
        sta $d402,y
        sta vpwl,x
        jsr sfetch
        ldy voff,x
        sta $d403,y
        sta vpwh,x
        jmp srun
cloop   jsr sfetch
        sta vcnt,x
        lda sndp
        sta vll,x
        lda sndp+1
        sta vlh,x
        jmp srun
cend    dec vcnt,x
        beq +
        lda vll,x
        sta sndp
        lda vlh,x
        sta sndp+1
+       jmp srun
cjump   jsr sfetch
        pha
        jsr sfetch
        sta sndp+1
        pla
        sta sndp
        jmp srun
creg    jsr sfetch
        pha
        jsr sfetch
        sta sval
        pla
        tay
        lda sval
        sta $d400,y
        cpy #24
        bne +
        sta volume
+       jmp srun

; start the sounds queued by the frame about to be shown
sndcues ldy #0
scue    cpy cuen
        bne +
        lda #0
        sta cuen
        rts
+
        sty sval
        ldx #>BANK              ; BANK + id * 3
        lda cues,y
        asl
        bcc +
        inx
        clc
+       adc cues,y
        bcc +
        inx
+       sta sndp
        stx sndp+1
        ldy #0
        lda (sndp),y
        tax
        iny
        lda (sndp),y
        sta vpl,x
        iny
        lda (sndp),y
        sta vph,x
        cpx #3
        bne +
        lda #$19                ; $D419-$D41F ignore writes
        sta voff+1
        lda #0
        sta giveb
+       ldy voff,x              ; the old sound fades for a whole tick, then the new one starts from silence
        jsr soften
        lda #0
        sta vsl,x
        sta vsh,x
        lda #2
        sta vwait,x
        sta vact,x
        ldy sval
        iny
        jmp scue

voff    .byte 0, 7, 14, 7
vad     .fill 4
vsr     .fill 4
vpwl    .fill 4
vpwh    .fill 4
vact    .fill 4
vwait   .fill 4
vpl     .fill 4
vph     .fill 4
vfl     .fill 4
vfh     .fill 4
vsl     .fill 4
vsh     .fill 4
vctl    .fill 4
vcnt    .fill 4
vll     .fill 4
vlh     .fill 4
sctl    .fill 26                ; control register of each SID voice, by offset
giveb   .byte 0
volume  .byte 8                 ; BASIC starts with this
sval    .byte 0
cuen    .byte 0
cues    .fill 8
notes   := []                   ; C0..B7, PAL clock
        .for i := 0, i < 96, i += 1
notes   ..= [int(440.0 * 2.0 ** ((i - 57) / 12.0) * 16777216.0 / 985248.0) <? 65535]
        .endfor
notelo  .byte <(notes)
notehi  .byte >(notes)

; ---------------------------------------------------------------- disk stream
; next byte of the stream in A; keeps X and Y
getbyte sta BANK1
rdptr   lda RING*256
        sta BANK0
        inc rdptr+1
        beq +
        rts
+       pha
        inc rdptr+2
        lda rdptr+2
        cmp #RINGEND
        bne +
        lda #RING
        sta rdptr+2
+       pla
        rts

; bytes in the ring: A = low, X = high
used    lda wr
        sec
        sbc rdptr+1
        pha
        lda wr+1
        sbc rdptr+2
        bcs +
        adc #RINGEND-RING
+       tax
        pla
        rts

; wait until Y pages + A bytes are buffered, or the file has ended; C=1 on error/STOP
need    sta cnt
        sty cnt+1
        lda playing
        beq +
        jsr used
        cpx minbuf
        bcs +
        lda rxstate
        cmp #RXEND
        beq +
        stx minbuf
+       jsr enough
        bcs nok
        lda playing
        beq nloop
        inc dry
        bne nloop
        inc dry+1
nloop   jsr sndpoll
        jsr pump
        lda rxstate
        cmp #RXERR
        beq nerr
        lda $dc01
        bpl nstop
        and #$10
        bne +
        sta early               ; SPACE on the start screen, still loading
+        jsr enough
        bcc nloop
nok     clc
        rts
nerr    sta result
nstop   sec
        rts
enough  lda rxstate
        cmp #RXEND
        beq +                   ; C=1
        jsr used
        cmp cnt
        txa
        sbc cnt+1
+       rts

rxinit  lda #0
        sta wr
        sta rdptr+1
        lda #RING
        sta wr+1
        sta rdptr+2
        lda #RXSTAT
        sta rxstate
        bit $dc0d               ; forget old bytes
toggle  lda $dd00               ; CLK edge = "send the next byte"
        eor #$10
        sta $dd00
        rts

; Take what the drive has ready, at most 32 bytes. Between blocks the drive may
; be busy with the disk, so this never waits there; within a block it does.
pump    lda rxstate
        cmp #RXDATA
        beq pdata
        bcs pout
        lda #8
        bit $dc0d
        beq pout
        lda rxstate
        bne pcount
        ldx $dc0c
        stx rxkind
        cpx #2
        bcc pblock
        cpx #$1f
        beq plast
        lda #RXERR
        sta rxstate
pout    rts
plast   lda #RXCOUNT
        sta rxstate
        jmp toggle
pcount  lda $dc0c
        sta rxleft
        bne +
        lda #RXEND
        sta rxstate
        rts
pblock  lda #254
        sta rxleft
+       lda #RXDATA
        sta rxstate
        lda #0                  ; the first data byte is requested when there is room
        sta key+1
        rts
pdata   jsr used
        cpx #RINGEND-RING-2     ; keep the ring from closing on itself
        bcs pout
        ldx #32
        ldy #0
        sta BANK1
        lda key+1
        bne ploop
        inc key+1
        jsr toggle
ploop   lda #8
-       bit $dc0d
        beq -
        lda $dc0c
        sta (wr),y
        inc wr
        bne +
        inc wr+1
        lda wr+1
        cmp #RINGEND
        bne +
        lda #RING
        sta wr+1
+       dec rxleft
        beq pdone
        lda $dd00
        eor #$10
        sta $dd00
        dex
        bne ploop
        sta BANK0
        rts
pdone   sta BANK0
        lda rxkind
        cmp #$1f
        beq +
        lda #RXSTAT
        sta rxstate
        jmp toggle
+       lda #RXEND
        sta rxstate
        rts

; burst command U0, fast load, file MOVIE, CHAPTER nn or CONTENTS; C=1 if the drive is not a fast one
opencmd lda #0
        tax
        jsr $ff68               ; SETBNK
        lda #0
        jsr $ffbd               ; SETNAM
        lda #15
        ldx device
        tay
        jsr $ffba               ; SETLFS
        jsr $ffc0               ; OPEN
        bcs +
        ldx #15
        jsr $ffc9               ; CHKOUT
        bcs +
        ldx #0
        lda jumpf
        beq +
        ldx #cmdchap-cmdtxt
+       lda inmenu
        beq +
        ldx #cmdtoc-cmdtxt
+
-       lda cmdtxt,x
        beq +
        jsr $ffd2
        inx
        bne -
+
        lda $0a1c               ; bit 6: the drive answered as fast serial
        sta tmp
        jsr $ffcc               ; CLRCHN sends the last byte and UNLISTEN
        bit tmp
        bvc +
        clc
        rts
+       jsr closecmd
        sec
        rts
cmdtxt  .byte $55, $30, $1f
        .byte $4d, $4f, $56, $49, $45                    ; MOVIE, or MOVIE x
cmdfilm .byte 0, 0, 0
cmdchap .byte $55, $30, $1f
        .byte $43, $48, $41, $50, $54, $45, $52, $20     ; CHAPTER nn
cmdnum  .byte $30, $30
cmdcfilm .byte 0, 0, 0
cmdtoc  .byte $55, $30, $1f
        .byte $43, $4f, $4e, $54, $45, $4e, $54, $53, 0  ; CONTENTS

closecmd jsr $ffcc
        lda #15
        jmp $ffc3

; ---------------------------------------------------------------- hardware
hwinit  lda $d501
        sta mmuold
        lda $d502
        sta mmuold+1
        lda $d506
        sta mmuold+2
        lda $ff00
        sta mmuold+3
        lda $d011
        sta vicold
        and #$6f                ; VIC off
        sta $d011
        lda $d030
        sta vicold+1
        lda #1                  ; 2 MHz
        sta $d030
        lda #$3e
        sta $d501
        lda #$7e
        sta $d502
        lda $d506
        and #$f0
        ora #$07                ; 16K common at the bottom
        sta $d506
        sta BANK0
        lda $0318
        sta nmiold
        lda $0319
        sta nmiold+1
        lda #<$ff33             ; RESTORE key: just return
        sta $0318
        lda #>$ff33
        sta $0319
        lda #$7f
        sta $dd0d
        sta $dc00               ; keyboard row with STOP and SPACE
        lda #$ff
        sta $d02f
        sta $dd06
        sta $dd07
        ldx #0                  ; 1/60 s in CPU clocks
        lda $0a03
        beq +
        ldx #2
+       lda clocks,x
        sta $dd04
        lda clocks+1,x
        sta $dd05
        lda #$51                ; B counts A
        sta $dd0f
        lda $dd0e
        and #$80
        ora #$11
        sta $dd0e
        lda #$10
        sta key
        rts
clocks  .word 1022727/60-1, 985248/60-1

hwrestore sei
        jsr sndoff
        lda $dd00               ; release CLK
        and #$ef
        sta $dd00
        bit $dc0d
        lda mmuold+2
        sta $d506
        lda mmuold
        sta $d501
        lda mmuold+1
        sta $d502
        lda mmuold+3
        sta $ff00
        lda vicold+1
        sta $d030
        lda vicold
        and #$7f
        sta $d011
        lda nmiold
        sta $0318
        lda nmiold+1
        sta $0319
        rts

vwrite  stx VDCA
        #wait
        sta VDCD
        rts
vread   stx VDCA
        #wait
        lda VDCD
        rts

vdcsave ldx #37
-       jsr vread
        sta vdcold,x
        dex
        bpl -
        rts
vdcmode ldx #1                  ; picture is exactly width x height cells
        lda width
        jsr vwrite
        lda #80                 ; centre it by moving the sync pulses
        sec
        sbc width
        lsr
        sta tmp
        lda vdcold+2
        sec
        sbc tmp
        #vset 2
        lda #25
        sec
        sbc height
        lsr
        sta tmp
        lda vdcold+7
        sec
        sbc tmp
        #vset 7
        lda height
        #vset 6
        lda #0
        #vset 12
        #vset 13
        #vset 27                ; no gap between rows
        lda vdcold+10
        and #$1f
        ora #$20                ; cursor off
        #vset 10
        lda vdcold+24
        and #$7f                ; block writes fill
        #vset 24
        lda vdcold+25
        and #$bf                ; attributes off
        #vset 25
        lda colour
        #vset 26

vclear  lda #0
        #vset 18
        #vset 19
        lda #$20
        ldx #31
        jsr vwrite
        lda #255
        ldy #8
        ldx #30
-       jsr vwrite
        dey
        bne -
        rts

; ASCII-ordered font at VDC $2000, made from the machine's own lower case set at $3000
font    lda #$21
        sta tmp                 ; ASCII code
fchar   lda tmp
        ldx #7
-       cmp special,x
        beq fspec
        dex
        bpl -
        cmp #$60                ; ASCII to screen code
        bcc +
        sbc #$60
        jmp fread
+       cmp #$5b
        bcs +
        cmp #$40
        bne fread
+       and #$1f
fread   ldy #$30
        jsr faddr
        ldy #0
-       ldx #31
        jsr vread
        sta glyph,y
        iny
        cpy #8
        bne -
        beq fwrite
fspec   txa
        asl
        asl
        asl
        tax
        ldy #0
-       lda glyphs,x
        sta glyph,y
        inx
        iny
        cpy #8
        bne -
fwrite  lda tmp
        ldy #$20
        jsr faddr
        ldy #0
-       lda glyph,y
        #vset 31
        iny
        cpy #8
        bne -
        inc tmp
        lda tmp
        cmp #$7f
        bne fchar
        rts
faddr   sty tmp+1               ; VDC address = Y*256 + A*16
        pha
        lsr
        lsr
        lsr
        lsr
        clc
        adc tmp+1
        #vset 18
        pla
        asl
        asl
        asl
        asl
        #vset 19
        rts
glyph   .fill 8
special .byte $5c, $5e, $5f, $60, $7b, $7c, $7d, $7e
glyphs  .byte $00,$60,$30,$18,$0c,$06,$03,$00   ; \
        .byte $18,$3c,$66,$00,$00,$00,$00,$00   ; ^
        .byte $00,$00,$00,$00,$00,$00,$00,$ff   ; _
        .byte $30,$18,$0c,$00,$00,$00,$00,$00   ; `
        .byte $0e,$18,$18,$70,$18,$18,$0e,$00   ; {
        .byte $18,$18,$18,$18,$18,$18,$18,$18   ; |
        .byte $70,$18,$18,$0e,$18,$18,$70,$00   ; }
        .byte $00,$00,$3b,$6e,$00,$00,$00,$00   ; ~

vdcrestore
        lda vdcold+1
        beq vrout               ; never set up
        ldx #0
-       lda restregs,x
        bmi +
        stx tmp
        tax
        lda vdcold,x
        jsr vwrite
        ldx tmp
        inx
        bne -
+       jsr vclear
        cli
        jsr $ff62               ; KERNAL: reload the character sets
        lda #147
        jsr $ffd2
vrout   rts
restregs .byte 1, 2, 6, 7, 10, 12, 13, 24, 25, 26, 27, $ff

introtx                         ; tools/mkd81.py adds the text here, so this stays last
        .cerror * > LIST, "code overlaps the draw list"
