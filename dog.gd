extends Node3D
class_name Dog
signal sfx(name: String, pos: Vector3, vol: float)
signal bite_result(hit: bool)
signal owner_bit()
signal eyeing_owner()
signal qte_start(who: String)
const TABLE_Y := 0.82
const FD := {"golden":[.030,.145,.115],"black":[.010,.115,.085],"white":[.036,.105,.092],"shiba":[.020,.122,.098],"tiger":[.011,.122,.09]}
var skel: Skeleton3D
var ids := {}; var par := {}; var rest := {}; var order: Array[String] = []; var G := {}
var kind := "golden"; var scl := 1.0
var skittish := 0.0; var fierce := 0.0; var nervous := .3
var stress := .15; var held := true; var grip := 1.0
var state := "idle"; var st_t := 0.0; var cool := 1.6; var dodge_cool := 1.2
var body_off := Vector3.ZERO; var body_t := Vector3.ZERO; var crouch := 0.0; var crouch_t := 0.0
var yaw := 0.0; var yaw_t := 0.0; var pos_t := Vector3.ZERO
var hy := 0.0; var hp := 0.0; var hy_t := 0.0; var hp_t := 0.0; var cy := 0.0; var cy_t := 0.0
var jaw := 0.0; var jaw_t := 0.0; var ear := 0.0; var ear_t := 0.0; var wag := 0.0; var time := 0.0
var look_at_p := Vector3(-1.2,1.3,.3); var look_timer := 0.0; var shake := 0.0; var treat_t := 0.0
var hand := Vector3(9,9,9); var lunge := 0.0; var bit := false; var pant := 0.0; var squirm := 0.0
var feet := {}; var hair_mats: Array[ShaderMaterial] = []
const LEGS := ["fL","fR","hL","hR"]
var inst: Node3D; var post := "stand"; var sit := 0.0; var lat := 0.0; var muzzled := false; var muzzle_mesh: MeshInstance3D; var qte_ok := false; var qte_on := false; var tgt := "hand"; var owner_pt := Vector3(-.2,1.2,-.3); var owner_cool := 3.0; var pet_acc := 0.0; var big := 1.0
func home() -> Vector3: return Vector3(.03,TABLE_Y,-.13 if post!="lat" else -.15)
func stab() -> float: return {"stand":1.,"sit":.6,"lat":.3}[post]
func set_post(p: String) -> void:
	if p==post: return
	post=p; pos_t=home(); yaw_t=0; crouch_t=0

func setup(k: String, shells: int) -> void:
	kind = k
	inst = load("res://assets/dog_%s.glb" % k).instantiate()
	add_child(inst)
	skel = inst.find_children("*","Skeleton3D",true,false)[0]
	for i in skel.get_bone_count():
		var n := skel.get_bone_name(i); ids[n]=i; rest[n]=skel.get_bone_global_rest(i)
		var p := skel.get_bone_parent(i); par[n]= skel.get_bone_name(p) if p>=0 else ""
	var todo: Array = ids.keys()
	while todo.size()>0:
		for n in todo.duplicate():
			if par[n]=="" or order.has(par[n]): order.append(n); todo.erase(n)
	scl = skel.global_transform.basis.get_scale().x
	var sh: Shader = load("res://fur.gdshader")
	var sh0 := sh
	if get_parent().web: # 網頁版毛髮改用頂點打光
		sh=Shader.new(); sh.code=sh0.code.replace("render_mode cull_back,","render_mode cull_back, vertex_lighting,").replace("//RIM","EMISSION=(col*.10+vec3(.030,.034,.040)*pow(1.-abs(dot(normalize(NORMAL),VIEW)),1.5))*(.35+shell);")
	var chain: ShaderMaterial = null
	var flen: float = FD[k][0]
	var num: int = clampi(int(shells*clampf(flen/.022,.55,1.25)),4,40)
	var base_mat: ShaderMaterial
	for i in range(num,-1,-1):
		var m := ShaderMaterial.new(); m.shader=sh if i>0 else sh0; m.set_shader_parameter("ntex",noise3()); m.set_shader_parameter("shell",float(i)/num); m.set_shader_parameter("soft",1. if get_parent().web else 0.)
		m.set_shader_parameter("density",{"golden":520.,"white":430.,"shiba":640.,"black":760.,"tiger":760.}[k])
		m.set_shader_parameter("curl",{"golden":.45,"white":.95,"shiba":.2,"black":.08,"tiger":.08}[k])
		if i==0: base_mat=m; continue
		if chain: m.next_pass=chain
		chain=m
	var eye := StandardMaterial3D.new(); eye.vertex_color_use_as_albedo=true; eye.roughness=.04; eye.metallic_specular=.8; eye.clearcoat_enabled=true; eye.clearcoat=1.; eye.clearcoat_roughness=.02
	if get_parent().web: eye.metallic_specular=.3; eye.clearcoat=.25
	var mouth := StandardMaterial3D.new(); mouth.vertex_color_use_as_albedo=true; mouth.roughness=.25
	for mi: MeshInstance3D in skel.find_children("*","MeshInstance3D",true,false):
		mi.extra_cull_margin=.5
		var nm := String(mi.name)
		if nm.begins_with("Muzzle"):
			var mm := StandardMaterial3D.new(); mm.albedo_color=Color(.09,.11,.16); mm.roughness=.82; mm.metallic_specular=.25; mi.material_override=mm; mi.visible=false; muzzle_mesh=mi; continue
		if nm.begins_with("Shell"): # 毛髮層：用低面數外殼，不投影；網頁版另用不含陰影的燈
			mi.material_override=chain; mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if get_parent().web: mi.layers=2
			continue
		mi.material_override = eye if nm.begins_with("Eyes") else (mouth if nm.begins_with("Mouth") else base_mat)
	pos_t=home(); position=pos_t; big=scl*({"white":.6,"shiba":.85}.get(kind,1.))
	for l in LEGS:
		feet[l]={"p":to_global(paw_rest(l)),"from":Vector3.ZERO,"to":Vector3.ZERO,"t":1.0}
	pose()

static var _n3: ImageTexture3D
static func noise3() -> ImageTexture3D:
	if _n3: return _n3
	var rng := RandomNumberGenerator.new(); rng.seed=7; var im: Array[Image]=[]
	for z in 32:
		var b := PackedByteArray(); b.resize(32*32*4)
		for i in b.size(): b[i]=rng.randi()%256
		im.append(Image.create_from_data(32,32,false,Image.FORMAT_RGBA8,b))
	_n3=ImageTexture3D.new(); _n3.create(Image.FORMAT_RGBA8,32,32,32,false,im); return _n3
func s2l(v: Vector3) -> Vector3: return v*scl
const SX := .17
func paw_rest(l: String) -> Vector3:
	var o: Vector3 = rest[l[0]+("3" if l[0]=="f" else "4")+l[1]].origin; var p := Vector3(o.x,0,o.z)
	if l[0]=="h": p=p.lerp(Vector3(SX-.15,0,o.z*1.55),sit)
	return s2l(p)
func bpos(n: String) -> Vector3: return skel.global_transform*(G[n].origin)
func nose() -> Vector3:
	var h: Transform3D = G["head"]; var tip: Vector3 = Vector3(rest["head"].origin.x-.16, rest["head"].origin.y-.012,0)
	return skel.global_transform*(h*(rest["head"].affine_inverse()*tip))
func attach(bone: String, rp: Vector3) -> Vector3: return skel.global_transform*(G[bone]*(rest[bone].affine_inverse()*rp))

func spots() -> Array:
	var ch: float=FD[kind][1]; var w: float=FD[kind][2]
	var n: Vector3=rest["neck1"].origin; var s: Vector3=rest["chest"].origin; var n2: Vector3=rest["neck2"].origin; var hipo: Vector3=rest["hips"].origin
	return [["肩胛間","chest",n+Vector3(.045,.035,0)],["左肩","chest",n+Vector3(.05,-.07,w*.88)],["右肩","chest",n+Vector3(.05,.005,-w*.52)],["左頸側","neck1",(n+n2)*.5+Vector3(.02,-.01,.062)],["背部中段","chest",s+Vector3(.05,.055,.01)],["腰部","hips",hipo+Vector3(-.03,.05,.02)]]

func caps() -> Array:
	var ch: float=FD[kind][1]; var w: float=FD[kind][2]; var f: float=FD[kind][0]*.45
	var r := (ch+w)*.5+f; var O := func(n: String, d: Vector3) -> Vector3: return attach(n,(rest[n] as Transform3D).origin+d)
	var a: Vector3=O.call("hips",Vector3(.0,-.03,0)); var b2: Vector3=O.call("spine",Vector3(0,-.058,0)); var c: Vector3=O.call("chest",Vector3(0,-.06,0)); var d: Vector3=O.call("neck1",Vector3(.02,-.088,0)); var e: Vector3=O.call("neck1",Vector3(0,-.035,0))
	var n2 := bpos("neck2"); var h := bpos("head"); var ns := nose(); r*=scl
	return [[a,b2,r*.86,"body"],[b2,c,r,"body"],[c,d,r,"body"],[e,n2,(.080+f)*scl,"neck"],[n2,h,(.07+f)*scl,"neck"],[h,h.lerp(ns,.45),(.058+f*.4)*scl,"head"],[h.lerp(ns,.5),ns,.034*scl,"head"]]

var sol: Array=[]; var sol_f := -1; var arms: Array=[]
# 狗全身（含四肢）的碰撞體，每格只算一次
func solid() -> Array:
	var fr_ := Engine.get_process_frames()
	if sol_f==fr_: return sol
	sol_f=fr_; sol=[]
	var f: float=FD[kind][0]*scl*.10
	for c in caps(): sol.append([c[0],c[1],c[2]-FD[kind][0]*scl*(.35 if c[3]!="head" else .05)-.004])
	for l in LEGS:
		var q: String=l[1]; var a := bpos(l[0]+"1"+q); var b := bpos(l[0]+"2"+q); var c := bpos(l[0]+"3"+q)
		var e := attach("f3"+q,rest["f3"+q].origin+Vector3(-.012,-rest["f3"+q].origin.y+.02,0)) if l[0]=="f" else bpos("h4"+q)
		if l[0]=="f": sol.append([a,b,.036*scl+f]); sol.append([b,c,.025*scl+f]); sol.append([c,e,.021*scl+f])
		else: sol.append([a,b,.052*scl+f]); sol.append([b,c,.030*scl+f]); sol.append([c,e,.020*scl+f])
	return sol
var act: Array=[]
# 只留下手附近的碰撞體，減少計算量
func focus(p: Vector3, r: float) -> void:
	act=[]
	for c in solid():
		var ab: Vector3=c[1]-c[0]; var t: float=clampf((p-c[0]).dot(ab)/maxf(ab.length_squared(),1e-8),0.,1.)
		if p.distance_to(c[0]+ab*t)-c[2]<r: act.append(c)
func sd(p: Vector3) -> float:
	var m := 9.0; var k := .035*scl
	for c in (act if not act.is_empty() else solid()):
		var ab: Vector3=c[1]-c[0]; var t: float=clampf((p-c[0]).dot(ab)/maxf(ab.length_squared(),1e-8),0.,1.); var d: float=p.distance_to(c[0]+ab*t)-c[2]
		var h: float=maxf(k-absf(m-d),0.)/k; m=minf(m,d)-h*h*k*.25
	return minf(m,p.y-TABLE_Y)
func grad(p: Vector3) -> Vector3:
	var e := .006
	var g := Vector3(sd(p+Vector3(e,0,0))-sd(p-Vector3(e,0,0)),sd(p+Vector3(0,e,0))-sd(p-Vector3(0,e,0)),sd(p+Vector3(0,0,e))-sd(p-Vector3(0,0,e)))
	return g.normalized() if g.length()>1e-6 else Vector3.UP
func ray(o: Vector3, d: Vector3) -> Dictionary:
	var best := {}; var bt := 99.0
	var cs := caps(); cs.append_array(arms); var t := .15
	# sphere trace against smooth capsule set
	for i in 48:
		var p := o+d*t; var m := 9.0; var mc: Array=[]
		for c in cs:
			var q := Geometry3D.get_closest_point_to_segment(p,c[0],c[1]); var dd: float = p.distance_to(q)-c[2]
			if dd<m: m=dd; mc=[q,c[3]]
		if m<.002:
			best={"p":p,"n":(p-mc[0]).normalized(),"part":mc[1]}; break
		t+=m*.95
		if t>2.2: break
	return best
# 視線越過狗背時：讓掃描器順著身體表面翻到正上方與另一側（越往上推，翻得越過去）
const WRAP_D := .15
func wrap(o: Vector3, d: Vector3) -> Dictionary:
	var bm := 9.; var bc: Array=[]; var bp := Vector3.ZERO; var bq := Vector3.ZERO
	for c in caps():
		if c[3]=="head": continue
		var pr := Geometry3D.get_closest_points_between_segments(o,o+d*2.2,c[0],c[1]); var m: float=pr[0].distance_to(pr[1])-c[2]
		if m<bm: bm=m; bc=c; bp=pr[0]; bq=pr[1]
	if bm>WRAP_D+.09: return {}
	var n0 := (bp-bq).normalized()
	if n0.y<.30: return {}
	var ax: Vector3=(bc[1]-bc[0]).normalized(); var f := d-n0*d.dot(n0); f-=ax*f.dot(ax)
	if f.length()<.05: return {}
	var th := deg_to_rad(lerpf(58.,24.,lat))*smoothstep(0.,1.,clampf(bm/WRAP_D,0.,1.)*.5)*2. if bm<WRAP_D else deg_to_rad(lerpf(58.,24.,lat))
	var n := (n0*cos(th)+f.normalized()*sin(th)).normalized()
	return {"p":bq+n*bc[2],"n":n,"part":bc[3]}
func dist_to(p: Vector3) -> float:
	var m := 9.0
	for c in caps(): m=minf(m,p.distance_to(Geometry3D.get_closest_point_to_segment(p,c[0],c[1]))-c[2])
	return m

func tick(dt: float, hand_p: Vector3, hand_v: float, petting: bool, active: bool) -> void:
	time+=dt; owner_cool-=dt; hand=hand_p; st_t+=dt; cool-=dt; dodge_cool-=dt; treat_t=maxf(0,treat_t-dt)
	var prox := dist_to(hand_p); var near_head := hand_p.distance_to(nose()) < .24*scl+.04
	if active:
		var up := 0.0
		if prox<.16 and not petting:
			up+=nervous*.10
			if hand_v>.55: up+=.35*nervous
			if near_head: up+=.30*(nervous+.2)
		if not held: up+=.05*nervous
		if petting and prox<.12: up-=.26
		else: up-=.035
		if treat_t>0: up-=.25
		if post=="lat": up+=.012+.03*nervous
		if muzzled: up+=.012
		stress=clampf(stress+up*dt,.0,1.)
	match state:
		"idle": _idle(dt,prox,active,near_head)
		"dodge":
			if st_t>.55: state="idle"; dodge_cool=randf_range(1.0,2.6)*(1.5-skittish*.7)*(1.6-stress)*(1. if held else .45); crouch_t=stress*.05*skittish
		"warn":
			var aim := hand if tgt=="hand" else owner_pt; look_at_p=look_at_p.lerp(aim,1-exp(-9*dt)); ear_t=1; jaw_t=(.10+.05*sin(time*38))*(.2 if muzzled else 1.); shake=.0025; crouch_t=.03*float(post=="stand")
			pet_acc=pet_acc+dt if petting else 0.
			if tgt=="owner" and (pet_acc>.45 or treat_t>0): _calm_down(); owner_cool=randf_range(9,15)
			elif st_t>warn_time() and not muzzled: state="qte"; st_t=0; qte_start.emit(tgt)
			elif st_t>warn_time(): state="lunge"; st_t=0; bit=false; sfx.emit("snap" if muzzled else "snarl",nose(),0.)
		"qte": # 慢動作撲咬，等玩家輸入指令
			var aim2 := hand if tgt=="hand" else owner_pt; look_at_p=look_at_p.lerp(aim2,1-exp(-22*dt)); lunge=minf(.45,lunge+dt*1.1); jaw_t=.85; ear_t=1; shake=.003
		"lunge":
			look_at_p=look_at_p.lerp(hand if tgt=="hand" else owner_pt,1-exp(-14*dt)); lunge=minf(1,lunge+dt*7.5); jaw_t=(1.0 if st_t<.17 else 0.0)*(.08 if muzzled else 1.)
			if not bit and st_t>.09 and st_t<.26 and tgt=="hand" and ((nose().distance_to(hand)<.105 and not qte_on) or (qte_on and not qte_ok)): bit=true; bite_result.emit(true)
			if not bit and tgt=="owner" and st_t>.13 and not (qte_on and qte_ok): bit=true; owner_bit.emit(); owner_cool=randf_range(16,26)
			if st_t>.32:
				if not bit: bite_result.emit(false); stress=maxf(0,stress-.08)
				state="recover"; st_t=0; qte_on=false
		"recover":
			lunge=move_toward(lunge,0,dt*3.5); jaw_t=.08
			if st_t>.7: _calm_down(); tgt="hand"; cool=randf_range(4.,7.)*(1.7-fierce*.8)
	if not state in ["lunge","recover","qte"]: lunge=move_toward(lunge,0,dt*4)
	_motion(dt)
func warn_time() -> float: return 1.3 if tgt=="owner" else lerpf(.65,.40,clampf(fierce*.6+stress*.4,0,1))
func qte_end(ok: bool) -> void:
	if state!="qte": return
	qte_on=true; qte_ok=ok; state="lunge"; st_t=0; bit=false; sfx.emit("snarl",nose(),2.)
func _calm_down() -> void:
	state="idle"; st_t=0; ear_t=.4*stress; jaw_t=0; shake=0; cool=maxf(cool,1.6); crouch_t=0
func _idle(dt: float, prox: float, active: bool, near_head: bool) -> void:
	look_timer-=dt; shake=.0016*clampf(stress*1.6-.5,0,1)
	ear_t=clampf(stress*1.1-.25,0,.8)
	if look_timer<0:
		look_timer=randf_range(.8,2.6)
		var opts := [Vector3(-1.4,1.25,.1),Vector3(-1.1,1.15,.9),Vector3(-.9,1.5,-.6),Vector3(-1.2,.9,.4)]
		look_at_p=opts.pick_random()
		if active and prox<.2 and randf()<.25+stress*.5: look_at_p=hand
	pant=1. if (stress<.35 and skittish<.5 and fierce<.5) or treat_t>0 else 0.
	jaw_t=(.26+.08*sin(time*17))*pant if fmod(time,9.)<6. else 0.
	if muzzled: jaw_t=.02*pant
	if treat_t>0: look_at_p=nose()+Vector3(-.2,-.12,.06); jaw_t=.25+.25*sin(time*22); return
	if not active: return
	if fierce>.3 and held and not muzzled and owner_cool<0 and cool<0 and stress>.32 and randf()<dt*1.1*fierce*stab()*(1.6-grip):
		tgt="owner"; pet_acc=0; state="warn"; st_t=0; sfx.emit("growl",nose(),2.); eyeing_owner.emit(); return
	if fierce>0 and cool<0 and prox<.17 and (stress>.42-.2*fierce or near_head):
		if randf()<dt*(1.0+3.*stress)*fierce*1.4*(stab() if held else 1.): 
			tgt="hand"; state="warn"; st_t=0; sfx.emit("growl",nose(),0.); return
	if skittish>0 and dodge_cool<0 and (prox<.15 or not held and randf()<dt*1.2):
		if randf()<dt*(1.2+3.*stress)*skittish*(3.6 if held else 9.): dodge()
func dodge() -> void:
	state="dodge"; st_t=0; squirm=1.
	var side := signf(position.z-hand.z+randf_range(-.05,.05)); if side==0.: side=1.
	if held:
		var k := stab(); pos_t=home()+Vector3(randf_range(-.09,.09),0,randf_range(-.03,.07))*k; yaw_t=randf_range(-.17,.17)*k; crouch_t=randf_range(.03,.09)*float(post=="stand")
	else:
		pos_t=Vector3(clampf(position.x+(1. if position.x<.03 else -1.)*randf_range(.12,.26),-.20,.24),TABLE_Y,randf_range(-.16,.04)); yaw_t=randf_range(-.65,.65); crouch_t=randf_range(.0,.10)*float(post=="stand")
	sfx.emit("claws",global_position,-4.)
	if randf()<.4: sfx.emit("whine",nose(),-6.)
	elif randf()<.25: sfx.emit("bark1",nose(),-3.)
func _motion(dt: float) -> void:
	squirm=move_toward(squirm,0,dt*1.4)
	var sp := 9. if state=="dodge" else 3.
	position=position.lerp(pos_t,1-exp(-sp*dt)); yaw=lerp_angle(yaw,yaw_t,1-exp(-sp*.8*dt)); rotation.y=yaw
	if held and state=="idle": yaw_t=move_toward(yaw_t,0,dt*.4); pos_t=pos_t.lerp(home(),1-exp(-.5*dt))
	sit=lerpf(sit,1. if post=="sit" else 0.,1-exp(-4.5*dt)); lat=lerpf(lat,1. if post=="lat" else 0.,1-exp(-4.*dt))
	var by: float=(rest["hips"].origin.y-.055)*scl
	inst.transform=Transform3D(Basis(Vector3.RIGHT,-PI*.5*lat),Vector3(0,sin(lat*PI)*.05+lat*(FD[kind][2]*scl+FD[kind][0]*scl*.25),lat*by))
	crouch=lerpf(crouch,crouch_t+lunge*.02,1-exp(-7*dt))
	# head aim
	var inv := skel.global_transform.affine_inverse(); var lp := inv*look_at_p
	var base: Vector3 = rest["neck2"].origin if G.is_empty() else (G["neck1"] as Transform3D).origin
	var d := lp-base; if not state in ["lunge","warn","qte"]: d=lp-rest["head"].origin
	d=d.normalized()
	var lim := 1.15 if held else 2.35
	if state in ["lunge","warn","qte"]: lim= (1.75-.35*grip)*(1. if post=="stand" else .8) if held else 2.6
	var cen := -.34*lat; lim=lerpf(lim,.75 if state in ["lunge","warn","qte"] else .22,lat)
	hy_t=clampf(atan2(d.z,-d.x),cen-lim,cen+lim); hp_t=clampf(-asin(clampf(d.y,-1,1)),lerpf(-.75,-.1,lat),lerpf(.95,.45,lat))
	var hs := 22. if state in ["lunge","qte"] else (9. if state=="warn" else 4.5)
	hy=lerpf(hy,hy_t,1-exp(-hs*dt)); hp=lerpf(hp,hp_t,1-exp(-hs*dt))
	cy_t=clampf(hy*.28,-.55,.55)*(1. if state in ["lunge","warn","qte"] else .35)*(.5 if held else 1.); cy=lerpf(cy,cy_t,1-exp(-hs*dt))
	jaw=lerpf(jaw,jaw_t,1-exp(-26*dt)); ear=lerpf(ear,ear_t,1-exp(-8*dt))
	wag=lerpf(wag,(1.-stress*1.7) if stress<.6 else -.4,1-exp(-3*dt))
	var off := Vector3(0,-crouch/scl*(1.-lat),0)
	off+=Vector3(randf_range(-1,1),randf_range(-1,1)*.4,randf_range(-1,1))*shake/scl
	off.z+=sin(time*21.)*.013*squirm*(1.-.7*lat); off.x+=sin(time*13.)*(.008+.012*lat)*squirm
	if lunge>0: off+=(inv*hand-rest["neck1"].origin).normalized()*lunge*(.035 if held else .09)
	body_off=body_off.lerp(off,1-exp(-20*dt))
	# feet
	for i in 4:
		var l: String=LEGS[i]; var f: Dictionary=feet[l]; var want := to_global(paw_rest(l)); want.y=TABLE_Y
		if f.t>=1.:
			var o1: Dictionary=feet[LEGS[(i+1)%4 if i%2==0 else i-1]]
			if f.p.distance_to(want)>.035 and o1.t>=.7: f.t=0.; f.from=f.p; f.to=want+(pos_t-position)*.25; f.to.y=TABLE_Y
		else:
			f.t=minf(1.,f.t+dt*(8. if state=="dodge" else 5.5)); var e: float=smoothstep(0.,1.,f.t); f.p=(f.from as Vector3).lerp(f.to,e)+Vector3(0,sin(e*PI)*.035,0)
	pose()

func _abs(n: String, b: Basis) -> void:
	G[n].basis=b*rest[n].basis
func sit_pitch() -> float:
	var hp0: Vector3=rest["hips"].origin; var sh: Vector3=rest["f1L"].origin; var dx := hp0.x-sh.x; var dy := sh.y-hp0.y; var R := sqrt(dx*dx+dy*dy)
	return clampf(asin(clampf((sh.y*.97-sit_h())/R,-.95,.95))-atan2(dy,dx),.2,1.05)
func sit_h() -> float: return FD[kind][1]*.72+.035
func pose() -> void:
	var inv := skel.global_transform.affine_inverse(); var P := sit_pitch()*sit
	var br := sin(time*(6.5 if pant>0 and not muzzled else 3.))*.012
	for n in order:
		var r: Transform3D=rest[n]
		if par[n]=="": G[n]=Transform3D(r.basis,r.origin.lerp(Vector3(SX,sit_h(),0),sit)+body_off)
		else: G[n]=G[par[n]]*((rest[par[n]] as Transform3D).affine_inverse()*r)
		match n:
			"hips": _abs(n,Basis(Vector3.UP,-cy*.25)*Basis(Vector3.BACK,-crouch*.6-P*1.08))
			"spine": _abs(n,Basis(Vector3.UP,cy*.25)*Basis(Vector3.BACK,-P))
			"chest": _abs(n,Basis(Vector3.UP,cy*.8)*Basis(Vector3.BACK,br+crouch*.8-P*.88))
			"neck1": _abs(n,Basis(Vector3.UP,cy+(hy-cy)*.38)*Basis(Vector3.BACK,hp*.35+lunge*.5+ear*.18-P*.42+lat*.30))
			"neck2": _abs(n,Basis(Vector3.UP,cy+(hy-cy)*.72)*Basis(Vector3.BACK,hp*.6+lunge*.6+ear*.15-P*.16+lat*.30))
			"head": _abs(n,Basis(Vector3.UP,hy)*Basis(Vector3.BACK,hp)*Basis(Vector3.RIGHT,sin(time*.7)*.05*(1.-lat)))
			"jaw": G[n].basis=(G["head"].basis*rest["head"].basis.inverse())*Basis(Vector3.BACK,jaw*.62)*r.basis
			"earL","earR":
				var s := 1. if n=="earL" else -1.
				G[n].basis=(G["head"].basis*rest["head"].basis.inverse())*Basis(Vector3.BACK,-ear*.75)*Basis(Vector3.RIGHT,s*(ear*.35+sin(time*2.3+s)*.03))*r.basis
			"tail1","tail2","tail3","tail4":
				var a := sin(time*(11.) - float(n[4].to_int())*.5)*.26*maxf(wag,0)*(1.-.8*lat)
				G[n].basis=Basis(Vector3.UP,a)*Basis(Vector3.BACK,-.30*maxf(-wag,0)*1.6*(1.-sit)+(sit*.85 if n=="tail1" else 0.))*G[n].basis
	for l in LEGS:
		var fr_: bool=l[0]=="f"; var sd := 1. if l[1]=="L" else -1.
		var a1: String=l[0]+"1"+l[1]; var a2: String=l[0]+"2"+l[1]; var a3: String=l[0]+"3"+l[1]
		var r1: Transform3D=rest[a1]; var r2: Transform3D=rest[a2]; var r3: Transform3D=rest[a3]
		var A: Vector3=G[a1].origin; var fp: Vector3=inv*(feet[l].p as Vector3)
		if lat>.001:
			var o: Vector3=r3.origin if fr_ else rest["h4"+l[1]].origin
			var kick := sin(time*15.+sd)*.03*squirm
			fp=fp.lerp(Vector3(o.x+(-.05 if fr_ else .03)+kick+sd*(.06 if fr_ else .095),.045+(.045 if sd>0 else 0.),o.z+(.012 if sd>0 else .016))+body_off,lat)
		var W := Vector3(fp.x,fp.y+r3.origin.y,fp.z); var b3 := Basis()
		if not fr_:
			var r4: Transform3D=rest["h4"+l[1]]; b3=Basis(Vector3.BACK,-1.22*sit); W=Vector3(fp.x,fp.y+r4.origin.y,fp.z)+b3*(r3.origin-r4.origin)
		var pole := Vector3(1,0,0) if fr_ else Vector3(-1,.9*sit,.55*sd*sit)
		var E := ik(A,W,r1.origin.distance_to(r2.origin),r2.origin.distance_to(r3.origin),pole)
		G[a1]=Transform3D(Basis(arc(r2.origin-r1.origin,E[0]-A))*r1.basis,A)
		G[a2]=Transform3D(Basis(arc(r3.origin-r2.origin,E[1]-E[0]))*r2.basis,E[0])
		G[a3]=Transform3D(b3*r3.basis,E[1])
		if not fr_:
			var r4b: Transform3D=rest["h4"+l[1]]; G["h4"+l[1]]=Transform3D(r4b.basis,E[1]+b3*(r4b.origin-r3.origin))
	for n in order:
		var loc: Transform3D=G[n] if par[n]=="" else (G[par[n]] as Transform3D).affine_inverse()*G[n]
		skel.set_bone_pose(ids[n],loc)
static func arc(a: Vector3, b: Vector3) -> Quaternion: return Quaternion(a.normalized(),b.normalized())
static func ik(A: Vector3, W: Vector3, l1: float, l2: float, pole: Vector3) -> Array:
	var d := W-A; var D := clampf(d.length(),.02,(l1+l2)*.9995); var u := d.normalized(); W=A+u*D
	var x := (l1*l1-l2*l2+D*D)/(2*D); var h := sqrt(maxf(l1*l1-x*x,0)); var p := (pole-u*pole.dot(u)).normalized()
	return [A+u*x+p*h,W]
