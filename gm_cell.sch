v {xschem version=3.4.8RC file_version=1.3}
G {}
K {}
V {}
S {}
F {}
E {}
N 0 -120 0 -100 {lab=vdd}
N -80 50 -80 100 {lab=gnd}
N 80 50 80 100 {lab=gnd}
N 0 100 0 120 {lab=gnd}
N -120 0 -80 0 {lab=a}
N 80 0 80 20 {lab=b}
N 80 0 120 0 {lab=b}
N 0 -100 80 -100 {lab=vdd}
N 0 100 80 100 {lab=gnd}
N -80 -20 -80 0 {lab=a}
N -80 10 -80 20 {lab=a}
N -80 -100 0 -100 {lab=vdd}
N -80 -100 -80 -50 {lab=vdd}
N 80 -100 80 -50 {lab=vdd}
N -80 100 0 100 {lab=gnd}
N 80 -10 80 0 {lab=b}
N -40 -50 -20 -50 {lab=b}
N -40 50 -20 50 {lab=b}
N -20 -10 -20 50 {lab=b}
N -20 -10 80 -10 {lab=b}
N -20 -50 -20 -10 {lab=b}
N 80 -20 80 -10 {lab=b}
N 20 -50 40 -50 {lab=a}
N 20 50 40 50 {lab=a}
N 20 10 20 50 {lab=a}
N -80 10 20 10 {lab=a}
N -80 0 -80 10 {lab=a}
N 20 -50 20 10 {lab=a}
C {sg13g2_pr/sg13_lv_pmos.sym} -60 -50 0 1 {name=M_p1
l=0.13u
w=16u
ng=16
m=1
model=sg13_lv_pmos
spiceprefix=X}
C {sg13g2_pr/sg13_lv_nmos.sym} -60 50 0 1 {name=M_n1
l=0.13u
w=8u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X}
C {sg13g2_pr/sg13_lv_pmos.sym} 60 -50 0 0 {name=M_p2
l=0.13u
w=16u
ng=16
m=1
model=sg13_lv_pmos
spiceprefix=X}
C {sg13g2_pr/sg13_lv_nmos.sym} 60 50 0 0 {name=M_n2
l=0.13u
w=8u
ng=8
m=1
model=sg13_lv_nmos
spiceprefix=X}
C {devices/iopin.sym} -120 0 0 1 {name=p1 lab=a}
C {devices/iopin.sym} 120 0 0 0 {name=p2 lab=b}
C {devices/iopin.sym} 0 -120 3 0 {name=p3 lab=vdd}
C {devices/iopin.sym} 0 120 1 0 {name=p4 lab=gnd}
