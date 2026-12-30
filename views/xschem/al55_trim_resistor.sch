v {xschem version=3.4.5 file_version=1.2}
G {}
K {}
V {}
S {}
E {}
T {al55_trim_resistor   /   Low-side string, high bits bypass 1/2/4 units} -240 -150 0 0 0.4 0.4 {layer=4}
C {iopin.sym} -240 0 0 0 {name=P0 lab=hi}
C {iopin.sym} -240 40 0 0 {name=P1 lab=lo}
C {iopin.sym} -240 80 0 0 {name=P2 lab=b0}
C {iopin.sym} -240 120 0 0 {name=P3 lab=b1}
C {iopin.sym} -240 160 0 0 {name=P4 lab=b2}
C {iopin.sym} -240 200 0 0 {name=P5 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 0 0 0 0 {name=RRbase w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 0 -30 0 0 {name=L0_0 lab=hi}
C {lab_pin.sym} 0 30 0 0 {name=L0_1 lab=s0}
N 20 0 175 0 {}
C {lab_pin.sym} 175 0 0 1 {name=L0_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 400 0 0 0 {name=RR0_0 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 400 -30 0 0 {name=L1_0 lab=s0}
C {lab_pin.sym} 400 30 0 0 {name=L1_1 lab=s1}
N 420 0 575 0 {}
C {lab_pin.sym} 575 0 0 1 {name=L1_2 lab=sub}
C {ics55_pr/nmod3p3_lp.sym} 800 0 0 0 {name=Mbypass0 w=4u l=1u nf=1 mr=1 m=1}
C {lab_pin.sym} 820 -30 0 1 {name=L2_0 lab=s0}
C {lab_pin.sym} 780 0 0 0 {name=L2_1 lab=b0}
C {lab_pin.sym} 820 30 0 1 {name=L2_2 lab=s1}
N 820 0 975 0 {}
C {lab_pin.sym} 975 0 0 1 {name=L2_3 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 1200 0 0 0 {name=RR1_0 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 1200 -30 0 0 {name=L3_0 lab=s1}
C {lab_pin.sym} 1200 30 0 0 {name=L3_1 lab=r1_1}
N 1220 0 1375 0 {}
C {lab_pin.sym} 1375 0 0 1 {name=L3_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 0 220 0 0 {name=RR1_1 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 0 190 0 0 {name=L4_0 lab=r1_1}
C {lab_pin.sym} 0 250 0 0 {name=L4_1 lab=s2}
N 20 220 175 220 {}
C {lab_pin.sym} 175 220 0 1 {name=L4_2 lab=sub}
C {ics55_pr/nmod3p3_lp.sym} 400 220 0 0 {name=Mbypass1 w=4u l=1u nf=1 mr=1 m=1}
C {lab_pin.sym} 420 190 0 1 {name=L5_0 lab=s1}
C {lab_pin.sym} 380 220 0 0 {name=L5_1 lab=b1}
C {lab_pin.sym} 420 250 0 1 {name=L5_2 lab=s2}
N 420 220 575 220 {}
C {lab_pin.sym} 575 220 0 1 {name=L5_3 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 800 220 0 0 {name=RR2_0 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 800 190 0 0 {name=L6_0 lab=s2}
C {lab_pin.sym} 800 250 0 0 {name=L6_1 lab=r2_1}
N 820 220 975 220 {}
C {lab_pin.sym} 975 220 0 1 {name=L6_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 1200 220 0 0 {name=RR2_1 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 1200 190 0 0 {name=L7_0 lab=r2_1}
C {lab_pin.sym} 1200 250 0 0 {name=L7_1 lab=r2_2}
N 1220 220 1375 220 {}
C {lab_pin.sym} 1375 220 0 1 {name=L7_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 0 440 0 0 {name=RR2_2 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 0 410 0 0 {name=L8_0 lab=r2_2}
C {lab_pin.sym} 0 470 0 0 {name=L8_1 lab=r2_3}
N 20 440 175 440 {}
C {lab_pin.sym} 175 440 0 1 {name=L8_2 lab=sub}
C {ics55_pr/re_ppo_sab_3t.sym} 400 440 0 0 {name=RR2_3 w=0.6u l=20u mr=1 flag_cc=1 format="@spiceprefix@name @pinlist @model w=@w l=@l mr=1 flag_cc=@flag_cc"}
C {lab_pin.sym} 400 410 0 0 {name=L9_0 lab=r2_3}
C {lab_pin.sym} 400 470 0 0 {name=L9_1 lab=lo}
N 420 440 575 440 {}
C {lab_pin.sym} 575 440 0 1 {name=L9_2 lab=sub}
C {ics55_pr/nmod3p3_lp.sym} 800 440 0 0 {name=Mbypass2 w=4u l=1u nf=1 mr=1 m=1}
C {lab_pin.sym} 820 410 0 1 {name=L10_0 lab=s2}
C {lab_pin.sym} 780 440 0 0 {name=L10_1 lab=b2}
C {lab_pin.sym} 820 470 0 1 {name=L10_2 lab=lo}
N 820 440 975 440 {}
C {lab_pin.sym} 975 440 0 1 {name=L10_3 lab=sub}
