extends Node3D
class_name DogOwner
var RATE := 8 if OS.has_feature("web") else 4 # 手機在 main.gd 不另外設定
var skel: Skeleton3D; var ids := {}; var par := {}; var rest := {}; var order: Array[String]=[]; var G := {}
var stance := "hold"; var post := "stand"; var blend := 1.0; var from := {}; var tr := {}; var pole := {}; var pfrom := {}
var lean := .2; var twist := 0.; var time := 0.0; var look := Vector3(0,1.1,.4); var hy := 0.0; var hp := .3; var mat: ShaderMaterial; var female := false; var belly := 0.; var phone: Node3D; var talk := 0.; var kind := "m1"; var hurt := 0.; var curl := {}; var el := {}; var tgt_el := {}; var dog_: Dog; var tick_n := 0
func setup(k: String) -> void:
	kind=k; female=k[0]=="f"; belly={"m2":.06,"f2":.03}.get(k,0.)
	var inst: Node3D=load("res://assets/owner_%s.glb" % k).instantiate(); add_child(inst); position=Vector3(0,0,-.52)
	skel=inst.find_children("*","Skeleton3D",true,false)[0]
	for i in skel.get_bone_count():
		var n := skel.get_bone_name(i); ids[n]=i; rest[n]=skel.get_bone_global_rest(i); var p := skel.get_bone_parent(i); par[n]=skel.get_bone_name(p) if p>=0 else ""
	var todo: Array=ids.keys()
	while todo.size()>0:
		for n in todo.duplicate():
			if par[n]=="" or order.has(par[n]): order.append(n); todo.erase(n)
	for s in ["R","L"]:
		curl[s]=[.3,.3,.3,.3,.3]
	mat=ShaderMaterial.new(); mat.shader=load("res://person.gdshader"); mat.set_shader_parameter("ntex",Dog.noise3())
	var eye := StandardMaterial3D.new(); eye.vertex_color_use_as_albedo=true; eye.roughness=.06
	for mi: MeshInstance3D in skel.find_children("*","MeshInstance3D",true,false):
		mi.extra_cull_margin=.5; mi.material_override=eye if String(mi.name).begins_with("Eyes") else mat
	phone=Node3D.new(); add_child(phone); var pm := MeshInstance3D.new(); var bm := BoxMesh.new(); bm.size=Vector3(.074,.152,.008); pm.mesh=bm; var m1 := StandardMaterial3D.new(); m1.albedo_color=Color(.03,.03,.04); m1.roughness=.18; pm.material_override=m1; phone.add_child(pm)
	var sc := MeshInstance3D.new(); var q := QuadMesh.new(); q.size=Vector2(.067,.142); sc.mesh=q; sc.position.z=.0046; var m2 := StandardMaterial3D.new(); m2.albedo_color=Color(.2,.35,.6); m2.emission_enabled=true; m2.emission=Color(.45,.65,1.); m2.emission_energy_multiplier=1.2; sc.material_override=m2; phone.add_child(sc); phone.visible=false
	for s in ["R","L"]: tr[s]=global_transform*Transform3D(Basis(),Vector3(-.2 if s=="R" else .2,1.1,.2)); pole[s]=Vector3(0,-1,0)
	from=tr.duplicate(); pfrom=pole.duplicate()
func outfit(d: Dictionary) -> void:
	for k in d: mat.set_shader_parameter(k,d[k])
func set_stance(s: String, p := "stand") -> void:
	if s==stance and p==post: return
	stance=s; post=p; blend=0; from=tr.duplicate(); pfrom=pole.duplicate()
static func fr(f: Vector3, u: Vector3) -> Basis:
	f=f.normalized(); u=(u-f*u.dot(f)).normalized(); return Basis(f,u,f.cross(u))
var cs := {}; var pick := {}; var sm := {}
const CAND := [[.70,-.25,1.,0.],[.55,-.25,1.,0.],[.85,-.25,1.,0.],[.70,-.7,.7,0.],[.85,-.7,.7,0.],[.70,-.2,.8,.6],[.85,-.2,.8,.6],[.70,-.2,.8,-.6],[.85,-.2,.8,-.6],[1.0,-.4,.9,0.],[1.0,-.2,.7,.7],[1.0,-.2,.7,-.7]]
func grip_at(d: Dog, a: Vector3, b: Vector3, side: float, i: int) -> Transform3D:
	var c: Array=CAND[i]; return push(d,place(d,a.lerp(b,c[0])+Vector3(0,.035,-.015),Vector3(side*.12+c[3],c[1],c[2]),"R" if side<0 else "L",.45))
func score(d: Dog, T: Transform3D) -> float:
	d.focus(T.origin+T.basis.x*.05,.20)
	var s := 0.
	for off in [[-.06,0.,.030],[0.,0.,.028],[.04,.03,.016],[.04,-.03,.016],[.09,.026,.012],[.09,-.026,.012],[.13,.02,.008],[.13,-.02,.008],[.17,.01,.004]]:
		var q: Vector3=T.origin+T.basis.x*off[0]+T.basis.z*off[1]; s+=maxf(0.,off[2]-d.sd(q))
	return s+absf(d.sd(T.origin+T.basis.x*.05)-.02)*.7
# 把手掌貼到狗的表面：手指方向順著前臂，沿表面切線走，手腕才不會折斷
var fdir_w := {"R":Vector3(1,0,.3),"L":Vector3(0,0,1)}
func place(d: Dog, seed_: Vector3, hint: Vector3, side: String, follow := .6, clear := .0185) -> Transform3D:
	d.focus(seed_,.16); var p := seed_
	for i in 4: p-=d.grad(p)*clampf(d.sd(p),-.04,.04)
	var n := d.grad(p); var fw: Vector3=fdir_w[side]; var h := hint.normalized().lerp(fw,follow); var f := (h-n*h.dot(n)).normalized(); var palm := p+n*clear; var w := palm-f*.055
	for i in 3:
		var q := d.sd(w)
		if q<.030: w+=d.grad(w)*(.030-q)
	f=(palm-w).normalized(); return Transform3D(fr(f,n),w)
func push(d: Dog, T: Transform3D) -> Transform3D:
	d.focus(T.origin+T.basis.x*.04,.16)
	for i in 7:
		var mv := Vector3.ZERO; var hit := false
		for off in [[-.03,.0,.030],[0.,.0,.030],[.04,.022,.019],[.04,-.022,.019],[.085,.024,.014],[.085,-.024,.014]]:
			var q: Vector3=T.origin+T.basis.x*off[0]+T.basis.z*off[1]; var dd := d.sd(q)
			if dd<off[2]: mv+=d.grad(q)*(off[2]-dd)*.55; hit=true
		if not hit: break
		T.origin+=mv.limit_length(.05)
	return T
func hand_pt() -> Vector3: return (tr["R"] as Transform3D).origin
func tick(dt: float, dog: Dog, distracted: bool) -> void:
	dog_=dog; tick_n+=1; time+=dt; talk=maxf(0,talk-dt); hurt=maxf(0,hurt-dt)
	blend=minf(1.,blend+dt*(1.5 if stance=="hold" else 3.2)); var e := smoothstep(0.,1.,blend)
	var T := {}; var P := {}; var s: float=dog.scl; var ch: float=Dog.FD[dog.kind][1]*s; var w: float=Dog.FD[dog.kind][2]*s; var fu: float=Dog.FD[dog.kind][0]*s*.5
	var ln := .06; var br := sin(time*1.6)*.006; var lk := dog.bpos("head"); var zt := -.60
	match stance:
		"hold":
			zt=-.525-belly*.5-(.03 if post=="lat" else 0.); var n := dog.bpos("neck1").lerp(dog.bpos("neck2"),.62); var nr := .066*s+fu
			if post!="lat":
				T["R"]=place(dog,n+Vector3(.0,.0,nr),Vector3(.90,.36,-.1),"R"); P["R"]=Vector3(-1,-.45,.45)
			if post=="stand":
				var b := dog.attach("spine",(dog.rest["spine"] as Transform3D).origin+Vector3(.02,-.055-Dog.FD[dog.kind][1]*.82,0))
				T["L"]=place(dog,b+Vector3(-.01,.0,w*.50),Vector3(-.16,.10,1),"L",.12); P["L"]=Vector3(.75,-.65,-.35)
				ln=.30+clampf((1.36-n.y)*1.25,0,.55)
			elif post=="sit":
				var h := dog.bpos("h1L").lerp(dog.bpos("h2L"),.45)
				T["L"]=place(dog,h+Vector3(.015,.01,.062*s+fu),Vector3(-.94,-.12,.0),"L",.5); P["L"]=Vector3(1,.1,.35)
				ln=.34+clampf((1.36-n.y)*1.25,0,.55)
			else:
				# 側躺時手要伸進兩腿之間：輪流試不同握點，挑最不會陷進身體的
				for q in [["R","f2R","f3R",-1.],["L","h2R","h3R",1.]]:
					var a0 := dog.bpos(q[1]); var b0 := dog.bpos(q[2])
					if tick_n%2==(0 if q[0]=="R" else 1):
						var ci: int=(tick_n/2)%CAND.size(); var t2 := grip_at(dog,a0,b0,q[3],ci); var sc := score(dog,t2)
						if not cs.has(q[0]): cs[q[0]]={}
						cs[q[0]][ci]=lerpf(cs[q[0]].get(ci,sc),sc,.5); var cur: int=pick.get(q[0],0)
						for k in cs[q[0]]: if cs[q[0]][k]<cs[q[0]].get(cur,99.)-.004: cur=k
						pick[q[0]]=cur
					var want_t := grip_at(dog,a0,b0,q[3],pick.get(q[0],0)); T[q[0]]=(sm[q[0]] as Transform3D).interpolate_with(want_t,.25) if sm.has(q[0]) and (sm[q[0]] as Transform3D).origin.distance_to(want_t.origin)<.3 else want_t
					sm[q[0]]=T[q[0]]; P[q[0]]=Vector3(q[3]*.75,.55,-.1)
				ln=.66+.12*(1.-s)
			var j := Vector3(randf_range(-1,1),randf_range(-1,1),randf_range(-1,1))*.004*dog.squirm
			for k in T: T[k].origin+=j
		"cross":
			var B := global_transform; var by := belly*.9+(.035 if female else 0.)
			T["R"]=B*Transform3D(fr(Vector3(1,.16,-.10),Vector3(-.05,.25,1)),Vector3(.000,1.120+br,.215+by)); P["R"]=Vector3(-.8,-1,-.3)
			T["L"]=B*Transform3D(fr(Vector3(-1,.12,-.35),Vector3(-.3,.3,1)),Vector3(.010,1.085+br,.165+by)); P["L"]=Vector3(.8,-1,-.3); ln=-.04; lk=Vector3(.1,1.62,.8)
			if fmod(time,7.)<2.5: lk=dog.bpos("head")
		"phone":
			var B2 := global_transform; var by2 := belly
			T["R"]=B2*Transform3D(fr(Vector3(.38,.78,.42),Vector3(-.2,-.42,1)),Vector3(-.095,1.17+br,.270+by2)); P["R"]=Vector3(-.6,-1,-.2)
			T["L"]=B2*Transform3D(fr(Vector3(-1,.10,.05),Vector3(-.05,.3,1)),Vector3(.04,1.075+br,.185+by2)); P["L"]=Vector3(.8,-1,-.1); ln=.04; lk=(T["R"] as Transform3D).origin+Vector3(.05,.08,0)
		"hurt":
			var B3 := global_transform; var sh := Vector3(sin(time*26.),cos(time*23.),0)*.012
			T["R"]=B3*Transform3D(fr(Vector3(.35,.85,.2),Vector3(-.3,0,1)),Vector3(-.07,1.20,.25+belly)+sh); P["R"]=Vector3(-.7,-1,-.2)
			T["L"]=B3*Transform3D(fr(Vector3(-.75,.45,.1),Vector3(.3,.1,1)),Vector3(.075,1.17,.27+belly)+sh); P["L"]=Vector3(.8,-1,-.2); ln=.22; lk=(T["R"] as Transform3D).origin
		_:
			T["R"]=global_transform*Transform3D(fr(Vector3(-.1,.95,.15),Vector3(-.2,.15,-1)),Vector3(-.30,1.30+br,.13+belly)); T["L"]=global_transform*Transform3D(fr(Vector3(.1,.95,.15),Vector3(.2,.15,-1)),Vector3(.30,1.32+br,.13+belly)); P["R"]=Vector3(-.7,-1,-.2); P["L"]=Vector3(.7,-1,-.2); ln=.02
	if stance=="hold": back=clampf(back+(.70-minf(reach.R,reach.L))*dt*.8,-.02,.16)     # 手肘太彎就往後退一點
	else: back=0.
	zt-=back
	if distracted and stance=="hold": lk=Vector3(1.6,1.5,.6)
	position.z=lerpf(position.z,zt,1-exp(-4*dt)); lean=lerpf(lean,ln,1-exp(-5*dt)); look=look.lerp(lk,1-exp(-5*dt))
	for k in ["R","L"]:
		tr[k]=(from[k] as Transform3D).interpolate_with(T[k],e); tr[k].origin+=Vector3(0,sin(e*PI)*.05,sin(e*PI)*(.10 if stance=="hold" else 0.)); tr[k]=push(dog,tr[k]); pole[k]=(pfrom[k] as Vector3).lerp(P[k],e)
	pose(dt)
	phone.visible=stance=="phone" and blend>.35
	if phone.visible:
		var h: Transform3D=tr["R"]; phone.global_transform=Transform3D(fr(-h.basis.z,h.basis.x).orthonormalized(),h.origin+h.basis.x*.105-h.basis.y*.036)
func pose(dt: float) -> void:
	var inv := skel.global_transform.affine_inverse(); var nod := sin(time*11.)*.035*minf(1.,talk*3.)
	for n in order:
		var r: Transform3D=rest[n]
		G[n]=r if par[n]=="" else G[par[n]]*((rest[par[n]] as Transform3D).affine_inverse()*r)
		match n:
			"hips": G[n].basis=Basis(Vector3.RIGHT,lean*.45)*r.basis
			"spine": G[n].basis=Basis(Vector3.RIGHT,lean)*Basis(Vector3.BACK,sin(time*.8)*.012)*r.basis
			"neck":
				var d: Vector3=(inv*look-G[n].origin-Vector3(0,.12,0)).normalized(); hy=lerpf(hy,clampf(atan2(d.x,d.z),-1.,1.),1-exp(-6*dt)); hp=lerpf(hp,clampf(-asin(d.y),-.3,.80),1-exp(-6*dt))
				G[n].basis=Basis(Vector3.UP,hy*.4)*Basis(Vector3.RIGHT,lerpf(lean,hp,.4))*r.basis
			"head": G[n].basis=Basis(Vector3.UP,hy)*Basis(Vector3.RIGHT,hp*.85+nod)*Basis(Vector3.BACK,sin(time*3.1)*.04*minf(1.,talk*3.))*r.basis
	var arms_ := []
	for s in ["R","L"]:
		var ra: Vector3=rest["ua"+s].origin; var rf: Vector3=rest["fa"+s].origin; var rh: Vector3=rest["ha"+s].origin; var sg := 1. if s=="R" else -1.
		var A: Vector3=G["ua"+s].origin; var T: Transform3D=inv*(tr[s] as Transform3D); T.basis=T.basis.orthonormalized()
		var l1 := ra.distance_to(rf); var l2 := rf.distance_to(rh); var u := (T.origin-A).normalized()
		if not el.has(s): el[s]=pole[s]; tgt_el[s]=pole[s]
		# 手肘：在肩—腕軸上轉一圈找位置，兼顧不碰狗、前臂旋轉與手腕角度都在人體範圍內
		if tick_n%RATE==(0 if s=="R" else RATE/2) or blend<.05:
			dog_.focus(skel.global_transform*A.lerp(T.origin,.6),.40)
			var p0: Vector3=((pole[s] as Vector3)-u*u.dot(pole[s])).normalized(); var bs := -99.; var bp := p0
			for i in 11:
				var a := (float(i)-5.)*.27; var pp := p0.rotated(u,a); var e2 := Dog.ik(A,T.origin,l1,l2,pp); var ws := wrist(s,A,e2[0],e2[1],pp,T.basis); var sc := 0.
				if stance=="hold":
					for h in [.35,.7,1.]: sc+=minf(0.,dog_.sd(skel.global_transform*(e2[0] as Vector3).lerp(e2[1],1.-h))-.043)*14.
					sc+=minf(0.,dog_.sd(skel.global_transform*A.lerp(e2[0],.6))-.05)*6.
				sc-=maxf(0.,absf(ws.swing)-.55)*1.4+maxf(0.,-ws.twist-.15)*1.2+maxf(0.,ws.twist-2.5)*1.2
				sc-=maxf(0.,.62-A.distance_to(e2[1])/(l1+l2))*.0; sc-=absf(a)*.10+pp.angle_to(el[s])*.05
				if sc>bs: bs=sc; bp=pp
			tgt_el[s]=bp
		el[s]=(el[s] as Vector3).lerp(tgt_el[s],1-exp(-10*dt)); var pv: Vector3=((el[s] as Vector3)-u*u.dot(el[s])).normalized()
		var E := Dog.ik(A,T.origin,l1,l2,pv); var W := wrist(s,A,E[0],E[1],pv,T.basis)
		var tw := clampf(W.twist,-.3,2.95)*sg; var fd: Vector3=((E[1] as Vector3)-(E[0] as Vector3)).normalized()
		# 手腕彎曲上限約 63 度
		var sq: Quaternion=W.sq; var ang := sq.get_angle(); if ang>PI: ang=TAU-ang
		if ang>1.1: sq=Quaternion.IDENTITY.slerp(sq,1.1/ang)
		var Rf: Basis=W.rf; var Rh := Basis(sq)*Basis(fd,tw)*Rf
		G["ua"+s]=Transform3D((W.ru as Basis)*rest["ua"+s].basis,A); G["fa"+s]=Transform3D(Rf*rest["fa"+s].basis,E[0])
		var qh := (W.ru as Basis).get_rotation_quaternion().slerp(Rf.get_rotation_quaternion(),.5); G["el"+s]=Transform3D(Basis(qh)*rest["el"+s].basis,E[0])
		if stance=="hold": reach[s]=A.distance_to(T.origin)/(l1+l2)
		G["ft"+s]=Transform3D(Basis(fd,tw*.62)*Rf*rest["ft"+s].basis,E[0]+Rf*(rest["ft"+s].origin-rf)); G["ha"+s]=Transform3D(Rh*rest["ha"+s].basis,E[1])
		dbg[s]=[rad_to_deg(ang),rad_to_deg(W.twist)]
		var gt := skel.global_transform; fdir_w[s]=(fdir_w[s] as Vector3).lerp((gt.basis*fd).normalized(),1-exp(-8*dt)).normalized()
		fingers(s,dt)
		var h0: Vector3=gt*(E[1] as Vector3); arms_.append([gt*(E[0] as Vector3),h0,.040,"arm"]); arms_.append([h0,h0+(gt.basis*Rh*Vector3(0,0,1)).normalized()*.10,.030,"arm"])
	if stance=="hold" and blend>.8: dog_.arms=arms_
	else: dog_.arms=[]
	for n in order: skel.set_bone_pose(ids[n],G[n] if par[n]=="" else (G[par[n]] as Transform3D).affine_inverse()*G[n])

var fwant := {"R":[.3,.3,.3,.3,.1],"L":[.3,.3,.3,.3,.1]}; var dbg := {}; var reach := {"R":.8,"L":.8}; var back := 0.
static func frame3(d: Vector3, h: Vector3) -> Basis:
	h=(h-d*h.dot(d)).normalized(); return Basis(d,h,d.cross(h))
# 由骨架算出上臂、前臂的旋轉，以及手相對前臂的「旋轉」與「彎曲」
func wrist(s: String, A: Vector3, E: Vector3, W: Vector3, p: Vector3, hb: Basis) -> Dictionary:
	var a0: Vector3=rest["ua"+s].origin; var e0: Vector3=rest["fa"+s].origin; var w0: Vector3=rest["ha"+s].origin
	var u0 := (w0-a0).normalized(); var p0 := ((e0-a0)-u0*u0.dot(e0-a0)).normalized(); var h0 := u0.cross(p0); var h1 := (W-A).normalized().cross(p)
	var ru := frame3((E-A).normalized(),h1)*frame3((e0-a0).normalized(),h0).inverse(); var fd := (W-E).normalized(); var rf := frame3(fd,h1)*frame3((w0-e0).normalized(),h0).inverse()
	var hw := hb*fr(Vector3(0,-.02,1),Vector3(0,1,.02)).inverse(); var rel := hw*rf.inverse()        # 手的目標旋轉（相對前臂）
	var q := rel.get_rotation_quaternion(); var pr := Vector3(q.x,q.y,q.z).dot(fd); var tq := Quaternion(fd.x*pr,fd.y*pr,fd.z*pr,q.w).normalized() if absf(pr)+absf(q.w)>1e-5 else Quaternion.IDENTITY
	var tw := 2.*atan2(pr,q.w); tw=wrapf(tw,-PI,PI); var sq := q*tq.inverse(); var sw := sq.get_angle(); if sw>PI: sw=TAU-sw
	return {"ru":ru,"rf":rf,"twist":wrapf(tw*(1. if s=="R" else -1.),-PI*.4,PI*1.6),"sq":sq,"swing":sw}
# 手指：依關節活動範圍彎曲，彎到剛好碰到狗為止；四指互相牽動
const MCP := .80
const PIP := 1.10
const DIP := .65
func fingers(s: String, dt: float) -> void:
	var H: Transform3D=G["ha"+s]; var Hr: Transform3D=rest["ha"+s]; var R0 := H.basis*Hr.basis.inverse(); var gt := skel.global_transform; var U: Vector3=(R0*Vector3(0,1,.02)).normalized(); var want := [0.,0.,0.,0.,0.]
	for i in 5:
		var b0: Vector3=H*(Hr.affine_inverse()*rest["k%s%d0" % [s,i]].origin); var v0: Vector3=R0*(rest["k%s%d1" % [s,i]].origin-rest["k%s%d0" % [s,i]].origin); var v1: Vector3=R0*(rest["k%s%d2" % [s,i]].origin-rest["k%s%d1" % [s,i]].origin); var v2 := v1*.75
		var ax := U.cross(v0).normalized()
		var w := .32+.05*i
		if i==4: w=.12
		if stance=="phone" and s=="R": w=.62 if i<4 else .45
		elif stance=="cross": w=.42 if i<4 else .1
		elif stance=="hurt": w=.7 if s=="L" else .35
		elif stance=="hold":
			w=curl[s][i]
			w=fwant[s][i]
			if tick_n%RATE==(1 if s=="R" else RATE/2+1):
				if i==0: dog_.focus(gt*(H.origin+R0*Vector3(0,0,.10)),.14)
				w=0.; var mx := 10 if i<4 else 5
				for st in mx+1:
					var c := st*.115; var p1 := b0+v0.rotated(ax,c*MCP); var p2 := p1+v1.rotated(ax,c*(MCP+PIP)); var p3 := p2+v2.rotated(ax,c*(MCP+PIP+DIP))
					if dog_.sd(gt*((p1+b0)*.5))<.0085 or dog_.sd(gt*p1)<.0095 or dog_.sd(gt*p2)<.0085 or dog_.sd(gt*p3)<.0070: break
					w=c
				if w>=mx*.115-.01: w=.38 if i<4 else .15          # 沒碰到東西就自然微彎
				fwant[s][i]=w
		want[i]=w
	var m: float=(want[0]+want[1]+want[2]+want[3])*.25
	for i in 5:
		var w2: float=clampf(want[i],m-.28,m+.28) if i<4 else want[i]
		if stance=="hold" and i<4: w2=minf(w2,want[i]+.04)
		curl[s][i]=lerpf(curl[s][i],w2,1-exp(-14*dt)); var c2: float=curl[s][i]
		var k0 := "k%s%d0" % [s,i]; var k1 := "k%s%d1" % [s,i]; var k2 := "k%s%d2" % [s,i]
		var b1: Vector3=H*(Hr.affine_inverse()*rest[k0].origin); var t0: Vector3=R0*(rest[k1].origin-rest[k0].origin); var t1: Vector3=R0*(rest[k2].origin-rest[k1].origin); var ax2 := U.cross(t0).normalized()
		var o1 := b1+t0.rotated(ax2,c2*MCP); var o2 := o1+t1.rotated(ax2,c2*(MCP+PIP))
		G[k0]=Transform3D(Basis(ax2,c2*MCP)*R0*rest[k0].basis,b1); G[k1]=Transform3D(Basis(ax2,c2*(MCP+PIP))*R0*rest[k1].basis,o1); G[k2]=Transform3D(Basis(ax2,c2*(MCP+PIP+DIP))*R0*rest[k2].basis,o2)
