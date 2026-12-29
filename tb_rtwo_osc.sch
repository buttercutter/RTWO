v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N -20 100 -20 160 {lab=bot_in}
N -60 160 -20 160 {lab=bot_in}
N -60 160 -60 220 {lab=bot_in}
N 20 100 20 160 {lab=bot_out}
N 20 160 60 160 {lab=bot_out}
N 60 160 60 220 {lab=bot_out}
N -20 -160 -20 -100 {lab=top_out}
N -60 -160 -20 -160 {lab=top_out}
N -60 -220 -60 -160 {lab=top_out}
N 20 -160 20 -100 {lab=top_in}
N 20 -160 60 -160 {lab=top_in}
N 60 -220 60 -160 {lab=top_in}
N 100 20 200 20 {lab=right_in}
N 200 0 200 20 {lab=right_in}
N 100 -20 180 -20 {lab=right_out}
N 180 -80 180 -20 {lab=right_out}
N 180 -80 320 -80 {lab=right_out}
N 320 -80 320 0 {lab=right_out}
N -180 -20 -100 -20 {lab=left_in}
N -180 -80 -180 -20 {lab=left_in}
N -320 -80 -180 -80 {lab=left_in}
N -320 -80 -320 0 {lab=left_in}
N -200 20 -100 20 {lab=left_out}
N -200 0 -200 20 {lab=left_out}
C {rtwo_s8p.sym} 0 0 0 0 {name=Xrtwo}
C {gm_cell.sym} 0 220 0 0 {name=Xgm_bot}
C {gm_cell.sym} 0 -220 0 0 {name=Xgm_top}
C {gm_cell.sym} 260 0 0 0 {name=Xgm_right}
C {gm_cell.sym} -260 0 0 0 {name=Xgm_left}
C {devices/lab_pin.sym} 0 160 0 0 {name=l1 sig_type=std_logic lab=vdd}
C {devices/gnd.sym} 0 280 0 0 {name=g1 lab=GND}
C {devices/lab_pin.sym} 0 -280 0 0 {name=l2 sig_type=std_logic lab=vdd}
C {devices/gnd.sym} 0 -160 0 0 {name=g2 lab=GND}
C {devices/lab_pin.sym} 260 -60 0 0 {name=l3 sig_type=std_logic lab=vdd}
C {devices/gnd.sym} 260 60 0 0 {name=g3 lab=GND}
C {devices/lab_pin.sym} -260 -60 0 0 {name=l4 sig_type=std_logic lab=vdd}
C {devices/gnd.sym} -260 60 0 0 {name=g4 lab=GND}
C {devices/vsource.sym} -420 -160 0 0 {name=Vdd value="pwl(0 0 20p 1.2)"}
C {devices/lab_pin.sym} -420 -190 0 0 {name=l5 sig_type=std_logic lab=vdd}
C {devices/gnd.sym} -420 -130 0 0 {name=g5 lab=GND}
C {devices/code_shown.sym} 420 -160 0 0 {name=NGSPICE only_toplevel=false value=".lib /foss/pdks/ihp-sg13g2/libs.tech/ngspice/models/cornerMOSlv.lib mos_tt
.include /foss/designs/RTWO/rtwo_s8p.sp
Ikick bot_out bot_in pulse(0 20u 50p 2p 2p 5p 10n)
Ikick2 right_out right_in pulse(0 20u 55p 2p 2p 5p 10n)
.options method=gear maxord=2 reltol=1e-3 abstol=1e-10 vntol=1e-5 gmin=1e-12
.control
tran 1p 5n
let v_bot   = v(bot_in)   - v(bot_out)
let v_right = v(right_in) - v(right_out)
let v_top   = v(top_in)   - v(top_out)
let v_left  = v(left_in)  - v(left_out)
set wr_singlescale
set wr_vecnames
wrdata /foss/designs/RTWO/rtwo_4phase.txt v_bot v_right v_top v_left
.endc"}
C {devices/lab_pin.sym} -20 100 0 0 {name=lp1 sig_type=std_logic lab=bot_in}
C {devices/lab_pin.sym} 20 100 0 1 {name=lp2 sig_type=std_logic lab=bot_out}
C {devices/lab_pin.sym} 100 20 3 0 {name=lp3 sig_type=std_logic lab=right_in}
C {devices/lab_pin.sym} 100 -20 1 0 {name=lp4 sig_type=std_logic lab=right_out}
C {devices/lab_pin.sym} 20 -100 0 1 {name=lp5 sig_type=std_logic lab=top_in}
C {devices/lab_pin.sym} -20 -100 0 0 {name=lp6 sig_type=std_logic lab=top_out}
C {devices/lab_pin.sym} -100 -20 1 0 {name=lp7 sig_type=std_logic lab=left_in}
C {devices/lab_pin.sym} -100 20 3 0 {name=lp8 sig_type=std_logic lab=left_out}
