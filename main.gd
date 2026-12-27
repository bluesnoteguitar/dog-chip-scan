extends Node3D
const L := preload("res://lines.gd")
const LOUD := preload("res://loud.gd")
const WEB_SPOT := .42
const WEB_OMNI := .6
const ENVN := {"clinic":"醫院診間","shelter":"收容所","hall":"活動中心"}
const POSTN := {"stand":"站姿","sit":"坐姿","lat":"側躺"}
const CASES := [
 {"name":"阿福","breed":"黃金獵犬・5 歲・公","note":"牠超乖，誰都可以摸","kind":"golden","sk":.0,"fi":.0,"nv":.25,"slip":.35,"time":90.,"need":0,"own":.0},
 {"name":"小黑","breed":"米克斯・2 歲・母","note":"會一直閃，你自己小心","kind":"black","sk":.85,"fi":.0,"nv":.6,"slip":.8,"time":110.,"need":2,"own":.3},
 {"name":"麻糬","breed":"小型混種・3 歲・公","note":"怕生，一緊張就亂竄","kind":"white","sk":1.0,"fi":.12,"nv":.75,"slip":.9,"time":110.,"need":1,"own":.3},
 {"name":"豆皮","breed":"柴犬・4 歲・公","note":"不會咬啦……應該","kind":"shiba","sk":.35,"fi":.85,"nv":.8,"slip":.8,"time":130.,"need":2,"own":.5},
 {"name":"虎哥","breed":"虎斑犬・6 歲・公","note":"上次有咬過人，小心","kind":"tiger","sk":.7,"fi":1.0,"nv":.95,"slip":1.0,"time":150.,"need":3,"own":.7}]
const FITS := {"m1":[[Color("3f5f7d"),Color("c8cfd3"),1.],[Color("2c2f36"),Color("2c2f36"),0.],[Color("caa84e"),Color("4d3c28"),1.]],"m2":[[Color("c9c4b8"),Color("c9c4b8"),0.],[Color("4a6a58"),Color("4a6a58"),0.],[Color("5f7fa8"),Color("dfe3e6"),1.]],"f1":[[Color("b8646e"),Color("b8646e"),0.],[Color("e3ddd0"),Color("e3ddd0"),0.],[Color("4f7c86"),Color("4f7c86"),0.]],"f2":[[Color("8a5a8c"),Color("e2d6e0"),1.],[Color("9c3f3a"),Color("9c3f3a"),0.],[Color("6f7f55"),Color("6f7f55"),0.]]}
var web := OS.has_feature("web") or OS.get_cmdline_user_args().has("--weblook")
var touch := OS.get_cmdline_user_args().has("--touch"); var pad: Control; var fps_t := 0.
var mode := "menu"; var level := 0; var case_: Dictionary=CASES[0]; var dog: Dog; var owner_: DogOwner
var left := 75.; var hp := 3; var treats := 3; var cover: Array[float]=[0.,0.,0.,0.,0.,0.]; var chip := 0; var chip_id := ""; var charge := 0.
var say := ""; var say_t := 0.; var flash := 0.; var time := 0.; var toofast := 0.; var rehold := 0.; var phone := 0.; var slip_at := .2; var next_phone := 20.
var scanning := false; var petting := false; var cur := Vector2(800,450); var results: Array=[]; var bites := 0; var total_bites := 0
var cam: Camera3D; var camx := 0.; var hand: Node3D; var lhand: Node3D; var hpos := Vector3(.3,1.2,.45); var hvel := 0.; var hvis := Vector3(.3,1.2,.45); var hn := Vector3.UP; var hdepth := .8; var lpos := Vector3(-.45,.95,.75); var retract := 0.; var recoil := 0.
var led: OmniLight3D; var hud: Control; var menu: Control; var players := {}; var pant_p: AudioStreamPlayer3D; var shells := 20; var trauma := 0.; var env := ""; var env_sel := "tour"; var env_node: Node3D; var wenv: Environment; var amb: AudioStreamPlayer; var need := 0; var asks := 0; var next_chat := 8.; var bag: Array=[]; var muzzle_t := 0.; var who := "m1"; var order_w: Array=[]; var obites := 0; var total_ob := 0; var post_w := ""; var post_wt := 0.; var thought := ""; var thought_t := 0.; var vol := 1; var vp: AudioStreamPlayer3D; var teach_post := "stand"; var qte := {}; var dodges := 0; var slow := 1.; var qflash := 0.; var duck := 0.; var lcd_t := 0.; var rv: AudioEffectReverb; var auto := ""; var done_t := 0.; var ui: CanvasLayer; var lp: SubViewport

# 手機直式／橫式：依視窗比例切換版面，轉手機時即時重排
var tall := false; var cur_card: Control
func _fit_screen() -> void:
	var w := get_window(); var t := w.size.y>w.size.x; var want := Vector2i(560,996) if t else Vector2i(996,560)
	if w.content_scale_size==want and tall==t: return
	var old := get_viewport().get_visible_rect().size; var rel := cur/old
	tall=t; w.content_scale_size=want; var s := get_viewport().get_visible_rect().size
	cur=clamp_cur(rel*s if mode=="play" else s*Vector2(.6,.5))
	if cam: cam.fov=_fov(0.)
	if pad: pad.held.clear(); pad.start.clear()
	if is_instance_valid(cur_card): _lay_card.call_deferred(cur_card)
func _fov(zo: float) -> float:
	var v := get_viewport().get_visible_rect().size
	return 58.-15.*zo if not tall else rad_to_deg(2.*atan(tan(deg_to_rad((56.-10.*zo)*.5))*v.y/v.x))
func clamp_cur(p: Vector2) -> Vector2:
	var s := get_viewport().get_visible_rect().size
	return p.clamp(Vector2(20,232),s-Vector2(20,352)) if tall else p.clamp(Vector2(20,20),s-Vector2(20,20))
func _lay_card(p: Control) -> void:
	if not is_instance_valid(p) or p.is_queued_for_deletion(): return
	for l: Control in p.find_children("*","Label",true,false):
		if l.has_meta("wrap"): (l as Label).autowrap_mode=TextServer.AUTOWRAP_WORD_SMART if tall else TextServer.AUTOWRAP_OFF
	for f: Control in p.find_children("*","HFlowContainer",true,false):
		var w := 0.; var k := 0
		for c: Control in f.get_children(): w+=c.get_combined_minimum_size().x; k+=1
		f.custom_minimum_size.x=0. if tall else w+maxf(k-1,0)*f.get_theme_constant("h_separation")+1
	if p is PanelContainer:
		var sb: StyleBoxFlat=p.get_theme_stylebox("panel"); var mg := 26. if tall else 44.; sb.content_margin_left=mg; sb.content_margin_right=mg; sb.content_margin_top=24. if tall else 34.; sb.content_margin_bottom=28. if tall else 36.
	p.size=Vector2.ZERO
	if tall:
		p.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE); p.grow_vertical=Control.GROW_DIRECTION_BEGIN; var e := 16. if p is PanelContainer else 40.
		p.offset_left=e; p.offset_right=-e; p.offset_bottom=-20. if p is PanelContainer else -56.; p.offset_top=p.offset_bottom
	else:
		p.set_anchors_and_offsets_preset(Control.PRESET_CENTER_LEFT); p.grow_vertical=Control.GROW_DIRECTION_BOTH; p.grow_horizontal=Control.GROW_DIRECTION_END
		p.offset_left=(34 if touch else 80) if p is PanelContainer else (50 if touch else 100); p.offset_right=p.offset_left
func flow(sep: int) -> HFlowContainer:
	var h := HFlowContainer.new(); h.add_theme_constant_override("h_separation",sep); h.add_theme_constant_override("v_separation",10); return h
func _ready() -> void:
	if OS.has_feature("web") and str(JavaScriptBridge.eval("matchMedia('(pointer: coarse)').matches ? 1 : 0",true)).begins_with("1"): touch=true
	if web: shells=12
	if touch: # 手機：介面放大、降低 3D 解析度與毛髮層數
		shells=6; get_viewport().positional_shadow_atlas_size=1024; _fit_screen(); get_window().size_changed.connect(_fit_screen); get_viewport().msaa_3d=Viewport.MSAA_DISABLED
	more=not web or ResourceLoader.exists("res://assets/dog_tiger.glb")
	randomize(); _world(); _hands(); _audio()
	ui=CanvasLayer.new(); add_child(ui); hud=load("res://hud.gd").new(); hud.m=self; ui.add_child(hud)
	if touch: pad=load("res://touch.gd").new(); pad.m=self; ui.add_child(pad)
	pass
	for a in OS.get_cmdline_user_args(): 
		if a.begins_with("--auto="): auto=a.substr(7)
		if a.begins_with("--shells="): shells=int(a.substr(9))
		if a.begins_with("--env="): env_sel=a.substr(6)
	spawn(0); show_menu()
	if auto!="" and ResourceLoader.exists("res://autotest.gd"): add_child(load("res://autotest.gd").new())

func _world() -> void:
	var we := WorldEnvironment.new(); var e := Environment.new(); wenv=e; e.background_mode=Environment.BG_COLOR; e.background_color=Color(.75,.8,.85); e.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR; e.ambient_light_color=Color(.86,.92,1.); e.ambient_light_energy=.30
	e.tonemap_mode=Environment.TONE_MAPPER_AGX; e.tonemap_exposure=1.02; e.ssao_enabled=true; e.ssao_radius=.35; e.ssao_intensity=2.2; e.ssil_enabled=true; e.ssil_radius=1.5; e.ssil_intensity=.8; e.glow_enabled=true; e.glow_intensity=.35; e.glow_bloom=.03; e.adjustment_enabled=true; e.adjustment_contrast=1.06; e.adjustment_saturation=1.0
	if web: e.tonemap_exposure=1.02; e.glow_enabled=false; e.adjustment_contrast=.94; e.adjustment_saturation=.88; e.ssao_enabled=false; e.ssil_enabled=false
	we.environment=e; add_child(we)
	cam=Camera3D.new(); cam.fov=58; cam.near=.04; cam.position=Vector3(0,1.66,.80); add_child(cam)
	var ca := CameraAttributesPractical.new(); ca.dof_blur_far_enabled=true; ca.dof_blur_far_distance=1.7; ca.dof_blur_far_transition=1.4; ca.dof_blur_amount=.045; cam.attributes=ca
	# 混音通道固定寫在 default_bus_layout.tres（網頁版不支援執行中才新增通道，也不支援效果器）
	rv=AudioEffectReverb.new()
	if not web:
		AudioServer.add_bus_effect(AudioServer.get_bus_index("Room"),rv)
		var vr := AudioEffectReverb.new(); vr.room_size=.3; vr.wet=.07; vr.damping=.6; AudioServer.add_bus_effect(AudioServer.get_bus_index("Voice"),vr)
		for bn in ["Amb","Room"]: # 飼主講話時自動壓低其他聲音
			var c := AudioEffectCompressor.new(); c.sidechain="Voice"; c.threshold=-32.; c.ratio=4.; c.attack_us=8000.; c.release_ms=350.; AudioServer.add_bus_effect(AudioServer.get_bus_index(bn),c)
		AudioServer.add_bus_effect(0,AudioEffectHardLimiter.new())
	else: AudioServer.set_bus_volume_db(AudioServer.get_bus_index("Room"),-4.)
func spot(p: Vector3, en: float, shadow := true, col := Color(1.,.97,.92), rng := 5.5) -> void:
	var l := SpotLight3D.new(); l.position=p; l.rotation_degrees=Vector3(-90,0,0); l.spot_angle=78; l.spot_range=rng; l.spot_attenuation=.8; l.spot_angle_attenuation=.6; l.light_energy=en*(WEB_SPOT if web else 1.); l.light_color=col; l.light_size=.28; l.shadow_enabled=shadow and not touch and (not web or env_node.get_child_count()<2); l.shadow_bias=.03; l.shadow_normal_bias=1.2; env_node.add_child(l)
	if web and l.shadow_enabled: # 陰影燈不照毛髮層，改由一盞同樣的無陰影燈照，省掉整隻狗重畫一遍
		l.light_cull_mask=0xFFFFD; var l2: SpotLight3D=l.duplicate(); l2.shadow_enabled=false; l2.light_cull_mask=2; env_node.add_child(l2)
func omni(p: Vector3, en: float, col: Color, rng := 3.6) -> void:
	if touch and env_node.get_child_count()>5: return
	var w := OmniLight3D.new(); w.position=p; w.omni_range=rng; w.light_energy=en*(WEB_OMNI if web else 1.); w.light_color=col; w.light_size=.4; w.light_specular=.35; env_node.add_child(w)
func _fast_room(room: Node3D) -> void:
	# 網頁版場地：一次畫完，燈光用公式直接算（免陰影、免多次疊畫）
	var sh: Shader=load("res://room_web.gdshader"); var cache := {}; var lp_ := PackedVector4Array(); var lc := PackedVector4Array()
	for l in env_node.get_children():
		if not l is Light3D or l.light_cull_mask==2: continue
		var col: Color=l.light_color.srgb_to_linear(); var sp := l is SpotLight3D
		lp_.append(Vector4(l.position.x,l.position.y,l.position.z,l.spot_range if sp else l.omni_range)); lc.append(Vector4(col.r*l.light_energy,col.g*l.light_energy,col.b*l.light_energy,1. if sp else 0.))
	var n := lp_.size(); while lp_.size()<8: lp_.append(Vector4()); lc.append(Vector4())
	var a := wenv.ambient_light_color.srgb_to_linear()*wenv.ambient_light_energy
	for mi: MeshInstance3D in room.find_children("*","MeshInstance3D",true,false):
		if String(mi.name).begins_with("ExamTable"): continue
		mi.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for i in mi.mesh.get_surface_count():
			var b := mi.mesh.surface_get_material(i) as BaseMaterial3D
			if b==null or b.transparency!=BaseMaterial3D.TRANSPARENCY_DISABLED: continue
			if not cache.has(b):
				var m := ShaderMaterial.new(); m.shader=sh; m.set_shader_parameter("tint",b.albedo_color); m.set_shader_parameter("metal",b.metallic); m.set_shader_parameter("rough",b.roughness)
				m.set_shader_parameter("lp",lp_); m.set_shader_parameter("lc",lc); m.set_shader_parameter("n",n); m.set_shader_parameter("amb",Vector3(a.r,a.g,a.b))
				if b.albedo_texture: m.set_shader_parameter("tex",b.albedo_texture)
				if b.emission_enabled:
					var e := b.emission.srgb_to_linear()*b.emission_energy_multiplier
					if b.emission_texture: m.set_shader_parameter("etex",b.emission_texture); e=Color(1,1,1)*b.emission_energy_multiplier
					m.set_shader_parameter("emit",Vector3(e.r,e.g,e.b))
				cache[b]=m
			mi.set_surface_override_material(i,cache[b])
var blob: MeshInstance3D
func _blob_tick() -> void:
	# 手機：不算即時陰影，用一片柔邊暗影墊在狗下面
	if blob==null:
		blob=MeshInstance3D.new(); var q := PlaneMesh.new(); q.size=Vector2(1.,1.); blob.mesh=q; var sm := ShaderMaterial.new(); sm.shader=Shader.new(); sm.shader.code="shader_type spatial; render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled; void fragment(){ float r=length(UV-.5)*2.; ALBEDO=vec3(0.); ALPHA=.62*pow(clamp(1.-r,0.,1.),1.3); }"; blob.material_override=sm; add_child(blob)
	blob.visible=dog!=null and is_instance_valid(dog); if not blob.visible: return
	var a: Vector3=dog.attach("chest",dog.rest["chest"].origin); var b: Vector3=dog.attach("hips",dog.rest["hips"].origin); var d := a-b; d.y=0; var c := (a+b)*.5
	blob.global_transform=Transform3D(Basis(Vector3.UP,atan2(-d.z,d.x)).scaled_local(Vector3(d.length()*1.6+.35,1,.62)),Vector3(c.x,dog.global_position.y+.003,c.z))
func set_env(n: String) -> void:
	if n==env: return
	env=n
	if env_node: env_node.queue_free()
	env_node=Node3D.new(); add_child(env_node)
	var room: Node3D=load({"clinic":"res://assets/room.glb","shelter":"res://assets/room_shelter.glb","hall":"res://assets/room_hall.glb"}[n]).instantiate(); env_node.add_child(room)
	var ps := Vector3(0,1.4,.2); var sz := Vector3(4.7,2.9,4.)
	match n:
		"clinic":
			spot(Vector3(-.7,2.6,.05),3.25); spot(Vector3(.9,2.6,-.15),2.6); omni(Vector3(.1,1.75,-1.75),.8,Color(.78,.9,1.)); omni(Vector3(.7,1.9,1.5),.38,Color(1,.95,.9),3.5)
			wenv.ambient_light_energy=.30; wenv.ambient_light_color=Color(.86,.92,1.); rv.room_size=.22; rv.damping=.6; rv.wet=.10
		"shelter":
			spot(Vector3(-.95,2.52,-.30),2.9,true,Color(.93,.98,1.),6.); spot(Vector3(1.05,2.52,.15),2.4,true,Color(.93,.98,1.),6.); omni(Vector3(0,2.5,-2.4),.9,Color(.80,.90,1.),4.2); omni(Vector3(-2.4,2.3,-.6),.6,Color(.85,.93,1.),3.6); omni(Vector3(.7,1.9,1.5),.32,Color(1,.95,.9),3.5)
			wenv.ambient_light_energy=.26; wenv.ambient_light_color=Color(.82,.90,.96); rv.room_size=.55; rv.damping=.35; rv.wet=.20; ps=Vector3(0,1.5,-.6); sz=Vector3(6.4,3.1,5.3)
		"hall":
			spot(Vector3(-.9,3.45,.2),3.3,true,Color(1,.98,.94),7.5); spot(Vector3(1.4,3.45,-1.),2.9,true,Color(1,.98,.94),7.5); spot(Vector3(-2.4,3.45,-4.4),3.6,false,Color(1,.98,.94),7.5); spot(Vector3(2.4,3.45,-4.6),3.2,false,Color(1,.98,.94),7.5); omni(Vector3(-4.,2.,-1.5),1.5,Color(.86,.94,1.),6.); omni(Vector3(4.,2.,-2.5),1.2,Color(.86,.94,1.),6.); omni(Vector3(.7,1.9,1.5),.32,Color(1,.95,.9),3.5)
			wenv.ambient_light_energy=.34; wenv.ambient_light_color=Color(.92,.95,1.); rv.room_size=.82; rv.damping=.28; rv.wet=.26; ps=Vector3(0,2,-2.2); sz=Vector3(10.,4.,9.4)
	if web: wenv.ambient_light_energy*=1.25; _fast_room(room)
	if not web: (cam.attributes as CameraAttributesPractical).dof_blur_far_distance=1.7 if n!="hall" else 2.6
	var rp := ReflectionProbe.new(); rp.position=ps; rp.size=sz; rp.box_projection=true; rp.interior=true; rp.ambient_mode=ReflectionProbe.AMBIENT_DISABLED; rp.update_mode=ReflectionProbe.UPDATE_ONCE; rp.enable_shadows=false; rp.cull_mask=0xFFFFF; if not touch: env_node.add_child(rp)
	if amb: amb.stream=players["amb_"+n]; amb.play()

# 直式畫面看得到更下面：補上手肘到肩膀的袖子，免得露出斷口
var uparm: Array=[]; var arm_dn := .45
func _uparm_tick() -> void:
	for i in 2:
		var u: MeshInstance3D=uparm[i]; var h: Node3D=[hand,lhand][i]; u.visible=tall and h.visible
		if not u.visible: continue
		var a: Vector3=h.global_transform*([Vector3(.116,-.004,.700),Vector3(-.048,.008,.478)][i]); var b := cam.global_position+cam.global_basis.x*(.30 if i==0 else -.30)+Vector3(0,-.62,.10); var y := b-a; var l := maxf(y.length(),.01); y/=l; var x := y.cross(Vector3.RIGHT if absf(y.x)<.9 else Vector3.UP).normalized()
		u.global_transform=Transform3D(Basis(x,y*(l+.13),x.cross(y)),(a+b)*.5)
func _hands() -> void:
	hand=Node3D.new(); add_child(hand); lhand=Node3D.new(); add_child(lhand)
	var glove := StandardMaterial3D.new(); glove.albedo_color=Color(.10,.24,.55); glove.roughness=.55; glove.metallic_specular=.35
	var nt := NoiseTexture2D.new(); nt.seamless=true; nt.as_normal_map=true; nt.bump_strength=2.5; var fn := FastNoiseLite.new(); fn.frequency=.035; nt.noise=fn; glove.normal_enabled=true; glove.normal_texture=nt; glove.normal_scale=.12; glove.uv1_triplanar=true; glove.uv1_scale=Vector3.ONE*14
	var sl := StandardMaterial3D.new(); sl.albedo_color=Color(.62,.68,.71); sl.roughness=.95; var nt2: NoiseTexture2D=nt.duplicate(); var f2 := FastNoiseLite.new(); f2.frequency=.12; nt2.noise=f2; sl.normal_enabled=true; sl.normal_texture=nt2; sl.normal_scale=.6; sl.uv1_triplanar=true; sl.uv1_scale=Vector3.ONE*9
	for kv in [[hand,"hand_r"],[lhand,"hand_l"],[hand,"scanner"]]:
		var i: Node3D=load("res://assets/%s.glb" % kv[1]).instantiate(); kv[0].add_child(i)
		for mi: MeshInstance3D in i.find_children("*","MeshInstance3D",true,false):
			var n := String(mi.name)
			if n.begins_with("Glove"): mi.material_override=glove
			elif n.begins_with("Sleeve"): mi.material_override=sl
			elif n=="LCD":
				lp=SubViewport.new(); lp.size=Vector2i(320,260); lp.render_target_update_mode=SubViewport.UPDATE_ONCE; add_child(lp); var c: Control=load("res://lcd.gd").new(); c.m=self; lp.add_child(c)
				var lm := StandardMaterial3D.new(); lm.albedo_texture=lp.get_texture(); lm.emission_enabled=true; lm.emission_texture=lp.get_texture(); lm.emission_energy_multiplier=.18; lm.roughness=.15; mi.material_override=lm
	for i in 2:
		var u := MeshInstance3D.new(); var cp := CapsuleMesh.new(); cp.radius=.066; cp.height=1.; cp.radial_segments=24; cp.rings=6; u.mesh=cp; var um: StandardMaterial3D=sl.duplicate(); um.uv1_world_triplanar=false; u.material_override=um; u.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF; u.visible=false; add_child(u); uparm.append(u)
	led=OmniLight3D.new(); led.position=Vector3(0,.03,-.03); led.omni_range=.13; led.light_energy=0; led.light_color=Color(.3,1,.5); hand.add_child(led)

const VAR := {"growl":["growl1","growl2","growl3"],"bark":["bark1","bark2","bark3"],"claws":["claws","claws2"],"cloth":["cloth","cloth2"],"whine":["whine","whine2","yelp"],"snarl":["snarl_bite1","snarl_bite2"]}
func _load_sfx() -> void:
	for n in LOUD.DB:
		if players.has(n) or not ResourceLoader.exists("res://assets/sfx/%s.wav" % n): continue
		var s: AudioStreamWAV=load("res://assets/sfx/%s.wav" % n)
		if n.begins_with("amb_") or n in ["pant","hum"]: s=s.duplicate(); s.loop_mode=AudioStreamWAV.LOOP_FORWARD; s.loop_begin=0; s.loop_end=int(round(s.get_length()*s.mix_rate))
		players[n]=s
func _audio() -> void:
	_load_sfx()
	amb=AudioStreamPlayer.new(); amb.bus="Amb"; amb.volume_db=0; add_child(amb)
	pant_p=AudioStreamPlayer3D.new(); pant_p.stream=players["pant"]; pant_p.volume_db=-80; pant_p.bus="Room"; add_child(pant_p); pant_p.play()
func sfx(n: String, p := Vector3.INF, v := 0.) -> void:
	if n=="bark" or n=="bark1": n={"white":["bark_s1","bark_s2"],"golden":["bark_big1"],"tiger":["bark_big1","bark3"]}.get(case_.kind,VAR.bark).pick_random()
	elif VAR.has(n): n=VAR[n].pick_random()
	var g: float=LOUD.DB[n]
	if p==Vector3.INF:
		var a := AudioStreamPlayer.new(); a.stream=players[n]; a.volume_db=v+g-6; add_child(a); a.play(); a.finished.connect(a.queue_free)
	else:
		var a := AudioStreamPlayer3D.new(); a.stream=players[n]; a.volume_db=v+g+1; a.bus="Room"; a.unit_size=2.; a.pitch_scale=randf_range(.95,1.06)
		if n.begins_with("growl") or n.begins_with("snarl") or n.begins_with("whine"): a.pitch_scale*={"white":1.35,"shiba":1.1,"tiger":.94}.get(case_.kind,1.)
		if n.begins_with("ow") or n.begins_with("ouch") or n.begins_with("sigh") or n=="tsk": a.max_db=9.; a.unit_size=1.5; a.volume_db=v+[2.,6.][maxi(vol,0)]
		add_child(a); a.global_position=p; a.play(); a.finished.connect(a.queue_free)

# 網頁版分兩包：核心包先開玩，其餘（另外兩個場地、四隻狗、三位飼主）背景下載
var more := true; var more_t := 0.; var more_do := Callable()
func _more_tick(rdt: float) -> void:
	more_t+=rdt
	if more_t<.4: return
	more_t=0.; var st := int(JavaScriptBridge.eval("window.restState||0",true))
	if st==100:
		if not ProjectSettings.load_resource_pack("/tmp/rest.pck",false): JavaScriptBridge.eval("window.restState=-1",true); return
		more=true; _load_sfx(); order_w=[] if mode=="menu" else order_w
		if order_w.size()==1: var o: Array=["m2","f1","f2"]; o.shuffle(); order_w=["m1"]+o+[["f1","m2"].pick_random()]
		if more_do.is_valid(): var f := more_do; more_do=Callable(); f.call()
	elif more_do.is_valid() and wait_l: wait_l.text="下載中斷，重新連線中" if st<0 else "其他狗狗和場地下載中 %d%%" % st
var wait_l: Label
var res_q := 1.; var res_up := 3 # res_up：避免在兩個解析度之間來回跳
func _gate(f: Callable, core: bool) -> bool:
	# 回傳 true 代表要先等背景下載
	if more or core: return false
	more_do=f; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE; var v := card("請稍候",[],[]); wait_l=lab("其他狗狗和場地下載中",21,Color(.82,.88,.87)); v.add_child(wait_l); return true
func spawn(i: int) -> void:
	if not more: env_sel="tour" if env_sel!="clinic" else env_sel; order_w=["m1"]
	level=i; case_=CASES[i]
	if order_w.is_empty(): order_w=["m1","m2","f1","f2"]; order_w.shuffle(); order_w.append(["f1","m2"].pick_random())
	set_env(["clinic","shelter","hall"][i%3] if env_sel=="tour" else env_sel)
	if dog: dog.queue_free()
	if owner_: owner_.queue_free()
	who=order_w[i%order_w.size()]; owner_=DogOwner.new(); add_child(owner_); owner_.setup(who)
	var f: Array=FITS[who].pick_random(); owner_.outfit({"shirt":f[0],"shirt2":f[1],"plaid":f[2],"cap":[Color("20262e"),Color("5a5148"),Color("7b2424")].pick_random(),"mask":[Color("7fb2cf"),Color("e8ecec"),Color("2a2c30"),Color("d9a5b0")].pick_random(),"skin":[Color("c79272"),Color("b98263"),Color("d2a283")].pick_random(),"hair":{"m1":Color("0f0c0a"),"m2":Color("77736e"),"f1":Color("1c120c"),"f2":Color("3a2114")}[who]})
	dog=Dog.new(); add_child(dog); dog.setup(case_.kind,shells); dog.skittish=case_.sk; dog.fierce=case_.fi; dog.nervous=case_.nv; dog.stress=.08+.25*case_.nv; dog.grip=1.-.35*case_.slip
	dog.sfx.connect(sfx); dog.bite_result.connect(_bite); dog.owner_bit.connect(_owner_bit); dog.qte_start.connect(_qte_start); dog.eyeing_owner.connect(func(): speak("飼主：「牠幹嘛這樣看我？」",1.8))
	need=0; asks=0; obites=0; dodges=0; qte={}; slow=1.; muzzle_t=0; post_wt=0; next_chat=randf_range(5,8); thought_t=0; owner_.set_stance("hold","stand"); owner_.blend=1.
	left=case_.time; cover=[0.,0.,0.,0.,0.,0.]; chip_id=""; charge=0; treats=3; bites=0; rehold=0; phone=0; next_phone=randf_range(16,28); slip_at=randf_range(.08,.32); say_t=0; done_t=0
	var r := randf(); chip=0 if (r<.16 or i==0) else (randi_range(1,5) if r<.84 else -1)
func start(i: int) -> void:
	if _gate(func(): start(i),i==0): return
	spawn(i); mode="play"
	if menu: menu.queue_free(); menu=null
	if auto=="": Input.mouse_mode=Input.MOUSE_MODE_HIDDEN if web else Input.MOUSE_MODE_CAPTURED
	cur=clamp_cur(get_viewport().get_visible_rect().size*(Vector2(.62,.5) if tall else Vector2(.62,.62))); speak("飼主：「%s。」" % case_.note)
	need=case_.need
	if need>0: dog.held=false; dog.grip=0; owner_.set_stance(["cross","phone"].pick_random()); owner_.blend=1.; dog.dodge_cool=.5
func speak(t: String, d := 3.2) -> void:
	say=t; say_t=d
	if t.begins_with("飼主"):
		if owner_: owner_.talk=minf(d,2.4)
		say_t=maxf(d,voice(t.trim_prefix("飼主：").replace("「","").replace("」",""))+.5)
# 播放預錄語音，回傳秒數
func voice(t: String, delay := 0.) -> float:
	if vp and is_instance_valid(vp): vp.queue_free()
	if vol<0 or mode!="play" or owner_==null: return 0.
	var f := "res://assets/voice/%s_%s.ogg" % [who,t.md5_text().left(10)]
	if not ResourceLoader.exists(f): return 0.
	vp=AudioStreamPlayer3D.new(); vp.stream=load(f); vp.bus="Voice"; vp.unit_size=1.5; vp.max_db=6.; vp.volume_db=([0.,5.] if not web else [-8.,-2.5])[vol]; vp.attenuation_filter_cutoff_hz=20500; owner_.add_child(vp); vp.position=Vector3(0,1.55,.15)
	if delay>0: get_tree().create_timer(delay).timeout.connect(func(): if is_instance_valid(vp) and not vp.playing: vp.play())
	else: vp.play()
	owner_.talk=vp.stream.get_length()+delay; return vp.stream.get_length()+delay
func osay(t: String, d := 3.2) -> void: speak("飼主：「%s」" % t,d)
func chatter() -> void:
	if bag.is_empty(): bag=L.CHAT.duplicate(); bag.shuffle()
	var c: Array=L.ENV[env].pick_random() if randf()<.25 else bag.pop_back()
	osay(c[0],maxf(2.8,c[0].length()*.17)); if c[1]!="": thought=c[1]; thought_t=4.2
	if randf()<.25: sfx("tsk" if randf()<.5 else ("sigh_f" if owner_.female else "sigh_m"),owner_.global_position+Vector3(0,1.55,.2),-6)
func covered() -> int: return cover.filter(func(v): return v>=1.).size()

func pause_game() -> void:
	mode="pause"; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE; card("暫停",["休息一下，狗狗也喘口氣。"],[["繼續",_resume],["回主選單",func(): spawn(0); show_menu()]])
func _input(ev: InputEvent) -> void:
	if touch and (ev is InputEventScreenTouch or ev is InputEventScreenDrag):
		if mode=="play": pad.handle(ev)
		return
	if ev is InputEventMouseMotion and not touch and mode=="play" and (web or Input.mouse_mode==Input.MOUSE_MODE_CAPTURED):
		var s := get_viewport().get_visible_rect().size; cur=(ev.position if web else cur+ev.relative*.9).clamp(Vector2(20,20),s-Vector2(20,20))
	if ev is InputEventKey and ev.pressed and not ev.echo:
		var kc: int=ev.physical_keycode if ev.physical_keycode!=0 else ev.keycode
		if mode=="play" and not qte.is_empty() and DIRS.has(kc): qte_key(DIRS[kc]); return
		if kc==KEY_F11: DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if DisplayServer.window_get_mode()!=DisplayServer.WINDOW_MODE_WINDOWED else DisplayServer.WINDOW_MODE_FULLSCREEN)
		if kc==KEY_ESCAPE:
			if mode=="play": pause_game()
			elif mode=="pause": _resume()
		elif mode=="play" and done_t<=0 and qte.is_empty():
			match kc:
				KEY_E: ask_hold()
				KEY_F: treat()
				KEY_N: declare_none()
				KEY_1: ask_post("stand")
				KEY_2: ask_post("sit")
				KEY_3: ask_post("lat")
				KEY_M: muzzle()
func _resume() -> void:
	mode="play"
	if menu: menu.queue_free(); menu=null
	Input.mouse_mode=Input.MOUSE_MODE_HIDDEN if web else Input.MOUSE_MODE_CAPTURED
func mouth() -> Vector3: return owner_.global_position+Vector3(0,1.55,.2)
func ask_hold() -> void:
	if rehold>0 or asks>0 and say_t>1.9 and need>0: return
	if dog.held and dog.grip>.75: osay(L.HELD.pick_random(),1.6); return
	if need>0:
		need-=1; asks+=1
		if need>0: osay((L.REFUSE if randf()<.6 else L.PERSUADE).pick_random(),2.8); return
	rehold=1.2; owner_.set_stance("hold",dog.post); phone=0; sfx("cloth",mouth()); osay(L.AGREE.pick_random(),2.)
func ask_post(p: String) -> void:
	if post_wt>0 or rehold>0: return
	if not dog.held: osay("我又沒在抓，你跟我說幹嘛？" if need>0 else "等一下，先讓我抱住牠啦！",2.); return
	if dog.post==p: return
	if dog.stress>.8 and p=="lat": speak("牠太緊張了，先安撫再側躺",2.2); sfx("beep_fail"); return
	post_w=p; post_wt=.9 if p!="lat" else 1.5; osay({"stand":"好，站起來站起來。","sit":"坐下！欸，坐下啦！","lat":"要放倒喔？你幫我扶一下腳。"}[p],2.)
func muzzle() -> void:
	if dog.muzzled: speak("已經戴好嘴套了",1.4); return
	if muzzle_t>0: return
	if not dog.held: speak("要先有人抱住，才能戴嘴套",2.); return
	if dog.stress>.7 or dog.state!="idle": speak("牠太激動，先安撫再戴",2.); sfx("beep_fail"); return
	muzzle_t=2.4; osay(L.MUZZLE.pick_random(),2.4)
func treat() -> void:
	if dog.muzzled: speak("戴著嘴套不能吃零食",1.6); return
	if treats<=0 or dog.state=="lunge" or (dog.state=="warn" and dog.tgt=="hand"): return
	treats-=1; dog.treat_t=3.5; sfx("treat",dog.nose()); dog.cool=maxf(dog.cool,4.); dog.dodge_cool=maxf(dog.dodge_cool,3.5)
func _owner_bit() -> void:
	obites+=1; total_ob+=1; trauma=.5; sfx("bite_hit",mouth()); sfx(["ow","ouch"].pick_random()+("_f" if owner_.female else "_m"),mouth(),2.)
	dog.held=false; dog.grip=0; owner_.set_stance("hurt"); need=2; asks=0; muzzle_t=0; post_wt=0; osay(L.BITTEN.pick_random(),2.8); next_chat=4.; dog.set_post("stand")
	owner_.hurt=3.2
func declare_none() -> void:
	if covered()<6 and not (chip>=0 and covered()==5 and cover[chip]<1.): speak("還有部位沒掃到，要掃滿 6 / 6 才能判定無晶片",2.6); sfx("beep_fail"); return
	if chip>=0: speak("還有部位沒掃到，要掃滿 6 / 6 才能判定無晶片",2.6); sfx("beep_fail"); return
	finish("無晶片",true)
# ---------- 閃咬 QTE：慢動作中依序按出方向
const DIRS := {KEY_W:0,KEY_UP:0,KEY_D:1,KEY_RIGHT:1,KEY_S:2,KEY_DOWN:2,KEY_A:3,KEY_LEFT:3}
func _qte_start(target: String) -> void:
	if mode!="play" or done_t>0: dog.qte_end(true); return
	var n := clampi(int(round(2.4+dog.fierce*1.4+dog.stress*1.0+randf_range(-.3,.5))),3,5); var ks := []
	for i in n:
		var k := randi()%4
		while i>=1 and ks[i-1]==k and randf()<.7: k=randi()%4
		ks.append(k)
	var T := .75+.45*n; qte={"keys":ks,"i":0,"t":T,"T":T,"err":0,"who":target}; muzzle_t=0; post_wt=0; scanning=false; sfx("beep_start",Vector3.INF,2.)
func qte_key(k: int) -> void:
	if qte.is_empty(): return
	if qte.keys[qte.i]==k:
		qte.i+=1; sfx("beep_start",Vector3.INF,4.)
		if qte.i>=qte.keys.size(): _qte_end(true)
	else:
		qte.err+=1; qte.t-=qte.T*.22; qflash=1.; sfx("beep_fail",Vector3.INF,2.)
		if qte.err>=3: _qte_end(false)
func _qte_end(ok: bool) -> void:
	var who_: String=qte.who; qte={}
	if ok:
		dodges+=1; sfx("cloth",Vector3.INF,4.); dog.stress=maxf(0,dog.stress-.12)
		if who_=="hand": recoil=1.
		else: dog.grip=maxf(.1,dog.grip-.2); osay(["好險！差一點咬到我！","你手腳滿快的嘛。"].pick_random(),2.)
	dog.qte_end(ok)
func _bite(hit: bool) -> void:
	if dog.muzzled:
		if hit: speak("嘴套擋住了，沒事！",1.6); trauma=.35
		return
	if hit:
		hp-=1; bites+=1; total_bites+=1; flash=1; trauma=1; recoil=1.; dog.stress=minf(1,dog.stress+.1); sfx("bite_hit"); dog.grip-=.3
		if hp<=0: finish("被咬傷",false)
		else: osay(L.PBITE.pick_random(),2.8)
	else: (speak(["咬空了，好險！","差一點！先讓牠冷靜"].pick_random(),1.5) if dog.tgt=="hand" else null)
func slip(msg: String) -> void:
	if not dog.held: return
	dog.held=false; dog.grip=0; owner_.set_stance("loose"); dog.set_post("stand"); muzzle_t=0; post_wt=0; osay(msg); sfx("cloth",mouth()); need=randi_range(1,2) if randf()<case_.own else 0; asks=0; dog.stress=minf(1,dog.stress+.08)
	if case_.sk>.3: dog.dodge_cool=.25

func _process(dt: float) -> void:
	dt=minf(dt,.05); time+=dt; say_t-=dt; flash=move_toward(flash,0,dt*1.1); trauma=move_toward(trauma,0,dt*1.8); toofast=move_toward(toofast,0,dt*2); recoil=move_toward(recoil,0,dt*1.2)
	var play := mode=="play"; qflash=move_toward(qflash,0,dt*4)
	if touch: _blob_tick()
	if not more: _more_tick(dt)
	if mode=="pause": return
	if mode=="teach" or mode=="end": dog.stress=.05; dog.grip=1.
	var rdt := dt
	if play and not qte.is_empty():
		qte.t-=dt
		if qte.t<=0 or done_t>0: _qte_end(false)
	slow=move_toward(slow,.16 if not qte.is_empty() else 1.,rdt*7.); dt*=slow
	if play and done_t<=0: _play(dt)
	if done_t>0:
		done_t-=dt
		if done_t<=0: _result()
	_move_hands(dt,play)
	dog.tick(dt,hvis if not petting else lpos,hvel,petting,play and done_t<=0 and retract<.7)
	if owner_.tr.has("R"): dog.owner_pt=owner_.hand_pt()
	owner_.tick(dt,dog,phone>0)
	pant_p.global_position=dog.nose(); pant_p.volume_db=lerpf(pant_p.volume_db,-7. if dog.jaw_t>.15 and dog.state=="idle" and dog.treat_t<=0 else -60.,1-exp(-5*dt))
	if web and mode!="menu": # 依實際幀數自動調整解析度
		fps_t+=rdt
		if fps_t>2.5: # 不用 scaling_3d_scale：在瀏覽器會讓每格多等約 30 毫秒，改調整畫布像素數
			fps_t=0; var f := Engine.get_frames_per_second(); var q := res_q
			if f<40: q=maxf(.55,q-(.15 if f<25 else .08))
			elif f>57 and res_up>0: q=minf(1.,q+.08)
			if q<res_q: res_up-=1
			if not is_equal_approx(q,res_q) and OS.has_feature("web"): res_q=q; JavaScriptBridge.eval("window.setRes&&setRes(%.2f)" % q,true)
	if web and amb: # 網頁版沒有自動壓低，手動處理
		var talking: bool=vp!=null and is_instance_valid(vp) and vp.playing; duck=lerpf(duck,-10. if talking else 0.,1-exp(-7*dt)); amb.volume_db=duck; pant_p.volume_db=minf(pant_p.volume_db,-9.+duck)
	dt=rdt
	lcd_t-=rdt
	if lcd_t<=0 and play: lcd_t=.12; lp.get_child(0).queue_redraw(); lp.render_target_update_mode=SubViewport.UPDATE_ONCE
	# camera
	var v := get_viewport().get_visible_rect().size; var n := (cur/v-Vector2(.5,.5)) if play else Vector2(sin(time*.15)*.2,0)
	if play and auto=="" and qte.is_empty(): camx=clampf(camx+Input.get_axis("ui_left","ui_right")*dt*.0+(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)))*dt*.8,-.62,.55)
	var tgt := Vector3(camx,1.66+sin(time*1.3)*.003,.82-absf(camx)*.18+(.16 if tall else 0.)); cam.position=cam.position.lerp(tgt,1-exp(-8*dt))
	var hh: float=(dog.FD[dog.kind][1]+dog.rest["chest"].origin.y)*dog.scl
	var up := 0. if not tall else (.10 if play else .42)
	cam.look_at(Vector3(({"menu":-.42,"end":-.50,"teach":-.46,"result":-.36}.get(mode,-.10))*(0.25 if tall and not play else 1.)+camx*.12+n.x*(.42 if tall else .16),.86-up+hh*.62-n.y*.12-dog.lat*.10,-.20)); var zo := 1.-clampf((slow-.16)/.84,0,1)
	if play and zo>.01:
		var foc := dog.nose().lerp(hvis if dog.tgt=="hand" else owner_.hand_pt(),.4); cam.quaternion=cam.quaternion.slerp(cam.global_transform.looking_at(foc).basis.get_rotation_quaternion(),zo*.65)
	cam.fov=_fov(zo); if tall: cam.rotate_object_local(Vector3.RIGHT,-.20*zo)
	cam.rotate_object_local(Vector3.BACK,(randf()-.5)*.05*trauma*trauma); cam.rotate_object_local(Vector3.RIGHT,(randf()-.5)*.05*trauma*trauma)

var near_i := -1
const RNG := [.088,.076,.112,.076,.088,.100] # 背側與遠側比較難貼準，容許距離放寬
func rng(i: int) -> float: return RNG[i]+(dog.lat*.045 if i in [0,4,5] else 0.) # 側躺時背朝飼主，手只能停在上緣
func _play(dt: float) -> void:
	left-=dt
	if left<=0: finish("時間到",false); return
	# owner grip
	if rehold>0:
		rehold-=dt
		if rehold<=0: dog.held=true; dog.grip=randf_range(.85,1.); slip_at=randf_range(.05,.30); dog.yaw_t=0
	elif dog.held:
		var s: float=case_.slip*dog.stab(); dog.grip-=dt*(.014+.022*s+ (.11*s if dog.state=="dodge" else 0.)+(.22*s if dog.state in ["warn","lunge"] else 0.)+.03*dog.stress+(.12 if phone>0 else 0.))
		if dog.grip<slip_at: slip(L.SLIP.pick_random())
	next_phone-=dt; phone-=dt
	if next_phone<0 and dog.held: next_phone=randf_range(18,34); phone=2.6; osay(L.PHONE.pick_random(),2.6); sfx("phone",mouth(),-4)
	if owner_.stance=="hurt" and owner_.hurt<=0: owner_.set_stance(["cross","phone"].pick_random()); osay(L.AFTER.pick_random(),2.8)
	elif owner_.stance=="loose" and owner_.blend>=1. and need>0 and say_t<=0: owner_.set_stance(["cross","phone"].pick_random())
	next_chat-=dt; thought_t-=dt
	if next_chat<0 and say_t<=0 and dog.state=="idle": next_chat=randf_range(5.5,10.); chatter() if need<=0 or randf()<.6 else osay(L.REFUSE.pick_random(),2.8)
	if post_wt>0:
		post_wt-=dt
		if post_wt<=0 and dog.held:
			dog.set_post(post_w); owner_.set_stance("hold",post_w); sfx("table_thud",dog.global_position,4. if post_w=="lat" else 0.); sfx("claws",dog.global_position,-4.); dog.stress=minf(1.,dog.stress+(.14 if post_w=="lat" else .03)); dog.grip=minf(1.,dog.grip+.25)
	if muzzle_t>0:
		muzzle_t-=dt; dog.dodge_cool=maxf(dog.dodge_cool,.4)
		if dog.state!="idle" or not dog.held: muzzle_t=0; speak("沒戴成，牠甩開了",1.8)
		elif muzzle_t<=0: dog.muzzled=true; dog.muzzle_mesh.visible=true; sfx("muzzle",dog.nose(),2.); dog.stress=minf(1.,dog.stress+.08)
	if chip_id!="": return
	var was := scanning
	if auto=="": scanning=(pad.has("drag") if touch else Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)) and not petting and retract<.4 and muzzle_t<=0 and qte.is_empty()
	if scanning and not was: sfx("beep_start",Vector3.INF,-6)
	var ant := hvis-hn*.03; var sp := dog.spots(); near_i=-1; var nd := 9.
	for i in 6: # 掃描圖上會亮出目前貼著的部位
		var e: float=ant.distance_to(dog.attach(sp[i][1],sp[i][2]))
		if e<rng(i) and e<nd and not (i==2 and dog.lat>.5): nd=e; near_i=i
	if scanning:
		for i in 6:
			var d: float=ant.distance_to(dog.attach(sp[i][1],sp[i][2]))
			if i==2 and dog.lat>.5: continue
			if d<rng(i):
				if hvel>.5: toofast=1.
				else:
					cover[i]=minf(1,cover[i]+dt*(.52 if d<rng(i)*.78 else .42))
					if i==chip and cover[i]>=1.: found(); return
func found() -> void:
	chip_id="900%02d??????%04d" % [randi()%100,randi()%10000]; sfx("beep_ok"); finish("晶片 "+chip_id,true)
func finish(why: String, ok: bool) -> void:
	if done_t>0: return
	var t: float=case_.time-left; var sc := 0
	if ok: sc=clampi(int(600+left*4.+(1.-dog.stress)*200.-bites*180-obites*150+dodges*40),100,1300)
	results.append({"name":case_.name,"why":why,"ok":ok,"t":t,"b":bites,"o":obites,"d":dodges,"s":sc}); done_t=1.9; scanning=false
	if not ok: sfx("beep_fail")
	if ok: speak("讀到了！" if chip>=0 else "全身掃過，確認沒有晶片",1.) if randf()<.4 else osay(L.DONE.pick_random(),2.); dog.stress*=.5; dog.state="idle"; dog.jaw_t=0

func _move_hands(dt: float, play: bool) -> void:
	var o := cam.global_position; var d := cam.project_ray_normal(cur); var hit := dog.ray(o,d) if play else {}
	if play and hit.is_empty(): hit=dog.wrap(o,d)
	if auto=="": petting=play and (pad.has("pet") if touch else Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)) and done_t<=0 and retract<.4 and qte.is_empty()
	var back: bool = play and qte.is_empty() and ((pad.has("back") if touch else Input.is_physical_key_pressed(KEY_SPACE)) if auto=="" else get_meta("back",false))
	retract=move_toward(retract,1. if back or recoil>.55 else 0.,dt*(8. if back or recoil>.55 else 3.2))
	var tp: Vector3; var tn := Vector3.UP
	var fur: float=dog.FD[dog.kind][0]*dog.scl
	if not hit.is_empty():
		hdepth=lerpf(hdepth,o.distance_to(hit.p),1-exp(-18*dt)); hit.n.y=maxf(hit.n.y,-.1); tn=(hit.n+Vector3(0,.35,.12)).normalized(); tp=hit.p+tn*(.020+fur*.25)
	else:
		tp=o+d*clampf(hdepth,.55,1.); tp.y=maxf(tp.y,.90); tp.z=maxf(tp.z,-.30)
		if tall: tp=o+d*clampf(hdepth,.78,1.05); tp.y=clampf(tp.y,.93,1.30); tp.z=clampf(tp.z,-.30,.30)
	var home := Vector3(.34+camx,1.10,.50); var rt := tp
	if not play or petting: rt=home
	if petting: rt=Vector3(.42+camx,1.12,.42)
	if done_t>0 and chip_id!="": rt=cam.global_position+cam.global_basis*Vector3(.07,-.09,-.36); tn=cam.global_basis*Vector3(0,.62,.78)
	rt=rt.lerp(home,smoothstep(0.,1.,retract))
	if not qte.is_empty() and qte.who=="hand": rt=rt.lerp(Vector3(.16+camx*.6,rt.y-.02,rt.z+.17),.75)
	var prev := hvis; hvis=hvis.lerp(rt,1-exp(-(13. if retract<.05 else 22.)*dt)); hvel=lerpf(hvel,prev.distance_to(hvis)/maxf(dt,.001),1-exp(-12*dt))
	if hit.is_empty() and done_t<=0 or not play or petting: tn=Vector3(-.1,1,.25).normalized()
	hn=hn.lerp(tn,1-exp(-10*dt)).normalized()
	hn.y=maxf(hn.y,.22); hn=hn.normalized()
	arm_dn=lerpf(arm_dn,(.45 if not tall else (.62 if not hit.is_empty() else 1.15)),1-exp(-8*dt))
	var z := Vector3(.42,-arm_dn,1.) if done_t<=0 or chip_id=="" else cam.global_basis*Vector3(.25,-.75,.6); z=(z-hn*z.dot(hn)).normalized()
	if done_t<=0: # 手肘不能低於桌面
		var lo := clampf((dog.global_position.y+.085-hvis.y)/.70,-1.,.6)
		if z.y<lo: var fl := Vector2(z.x,z.z).normalized()*sqrt(1.-lo*lo); z=Vector3(fl.x,lo,fl.y); hn=(hn-z*hn.dot(z)).normalized()
	hand.global_transform=Transform3D(Basis(hn.cross(z),hn,z).orthonormalized(),hvis+hn*.012+Vector3(0,sin(time*2.1)*.0012,0)); led.light_energy=(.05+.05*sin(time*20)) if scanning else (.4 if chip_id!="" and done_t>0 else 0.)
	# left hand
	if mode=="teach" or mode=="end": hand.visible=false; lhand.visible=false
	else: hand.visible=true; lhand.visible=true
	var lt := Vector3(-.50+camx,.92,.80); var ln := Vector3.UP
	if petting and not hit.is_empty(): ln=(hit.n+Vector3(0,.4,.1)).normalized(); lt=hit.p+ln*(.012+fur*.2)+Vector3(sin(time*4.2)*.035,0,.055)
	elif muzzle_t>0: lt=dog.nose()+Vector3(.03,.035,.075); ln=Vector3(0,.5,1)
	elif dog.treat_t>1.6: lt=dog.nose()+Vector3(-.03,-.075,.10); ln=Vector3(0,-1,.1)
	lpos=lpos.lerp(lt,1-exp(-9*dt)); var lz := Vector3(-.45,-.1,1.); lz=(lz-ln*lz.dot(ln)).normalized(); var tb := Basis(ln.cross(lz),ln,lz).orthonormalized()
	lhand.global_transform=Transform3D(lhand.global_basis.orthonormalized().slerp(tb,1-exp(-9*dt)),lpos)
	_uparm_tick()

# ---------- menus
func box(bg: Color) -> StyleBoxFlat:
	var s := StyleBoxFlat.new(); s.bg_color=bg; s.set_corner_radius_all(8); s.content_margin_left=22; s.content_margin_right=22; s.content_margin_top=11; s.content_margin_bottom=11; return s
func lab(t: String, sz: int, c := Color(.93,.95,.94)) -> Label:
	var l := Label.new(); l.text=t; l.add_theme_font_size_override("font_size",sz); l.add_theme_color_override("font_color",c); return l
func btn(t: String, f: Callable, main := true) -> Button:
	var b := Button.new(); b.text=t; b.add_theme_font_size_override("font_size",24 if main else 19); b.add_theme_stylebox_override("normal",box(Color(.06,.42,.42) if main else Color(1,1,1,.10))); b.add_theme_stylebox_override("hover",box(Color(.09,.54,.53) if main else Color(1,1,1,.2))); b.add_theme_stylebox_override("pressed",box(Color(.04,.3,.3))); b.pressed.connect(f); return b
func card(title: String, lines: Array, btns: Array, sel := 0) -> VBoxContainer:
	if menu: menu.queue_free()
	menu=Control.new(); menu.set_anchors_preset(Control.PRESET_FULL_RECT); ui.add_child(menu); var p := PanelContainer.new(); var sb := box(Color(.03,.05,.06,.86)); sb.content_margin_left=44; sb.content_margin_right=44; sb.content_margin_top=34; sb.content_margin_bottom=36; sb.set_corner_radius_all(14); p.add_theme_stylebox_override("panel",sb); menu.add_child(p)
	cur_card=p; _lay_card.call_deferred(p)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation",13); p.add_child(v); v.add_child(lab(title,42))
	for l in lines: var q := lab(l,21,Color(.82,.88,.87)); q.set_meta("wrap",1); v.add_child(q)
	var h := flow(14); v.add_child(h)
	for b in btns: h.add_child(btn(b[0],b[1],b==btns[sel]))
	return v
func opt(v: VBoxContainer, name_: String, items: Array, sel: Variant, f: Callable) -> void:
	var h := flow(10); var l := lab(name_,19); l.custom_minimum_size.x=110 if not tall else 94; h.add_child(l)
	for q in items:
		var b := btn(q[0],func(): f.call(q[1]); show_menu(); if more_do.is_valid(): _gate(more_do,false),q[1]==sel); b.add_theme_font_size_override("font_size",18); h.add_child(b)
		if tall:
			for s in ["normal","hover","pressed"]: var x: StyleBoxFlat=b.get_theme_stylebox(s); x.content_margin_left=12; x.content_margin_right=12
	v.add_child(h)
func _pick_env(x: String) -> void:
	if not more and x!="tour" and x!="clinic":
		more_do=_pick_env2.bind(x); return
	env_sel=x; spawn(0)
func _pick_env2(x: String) -> void: env_sel=x; spawn(0); show_menu()
func show_menu() -> void:
	mode="menu"; results=[]; hp=3; total_bites=0; total_ob=0; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	var v := card("掃到晶片了嗎？",["五隻狗、五位飼主，沒有一個好搞。","慢慢貼著毛移動掃描器，找出 15 碼晶片號碼。"],[["開始看診",func(): order_w=[]; start(0)],["保定教學",func(): teach("stand")],["離開",func(): get_tree().quit()]].slice(0,2 if web else 3))
	if touch: v.add_theme_constant_override("separation",10); (v.get_child(v.get_child_count()-1) as Container).add_child(btn("操作說明",how_to,false))
	var gr := GridContainer.new(); gr.columns=4; gr.visible=not touch; gr.add_theme_constant_override("h_separation",22); gr.add_theme_constant_override("v_separation",7)
	for k in [["滑鼠","移動掃描器"],["左鍵","按住掃描"],["右鍵","按住安撫"],["空白鍵","把手縮回來"],["E","拜託飼主抱住"],["1 / 2 / 3","站姿 / 坐姿 / 側躺"],["M","戴嘴套"],["F","給零食，每隻 3 份"],["A / D","左右移動"],["N","判定無晶片"],["W A S D","閃咬指令（方向鍵也行）"],["Esc","暫停"],["F11","切換全螢幕"],["",""]]:
		gr.add_child(lab(k[0],19,Color(1,.86,.55))); gr.add_child(lab(k[1],19))
	v.add_child(gr); v.move_child(gr,3)
	opt(v,"場地",[["巡迴","tour"],["醫院診間","clinic"],["收容所","shelter"],["活動中心","hall"]],env_sel,func(x): _pick_env(x))
	opt(v,"毛髮細緻度",([["低",3],["中",6],["高",12]] if touch else ([["低",10],["中",20],["高",32]] if not web else [["低",7],["中",12],["高",20]])),shells,func(x): shells=x; spawn(0))
	opt(v,"飼主音量",[["關",-1],["一般",0],["大聲",1]],vol,func(x): vol=x)
func how_to() -> void:
	card("手機操作",["手指在畫面上拖曳：移動掃描器，按著就會掃描。","慢慢移、貼著毛，太快讀不到。","往上推過狗背，掃描器會翻到正上方和另一側。","右側按鈕：按住「安撫」可以讓狗放鬆，","飼主鬆手就點「抱住」拜託他。","下方按鈕：換站姿、坐姿、側躺。","狗撲過來時：照指令方向滑動螢幕，或點方向鍵。"],[["知道了",show_menu]])
const TEACH := {
 "stand":["站姿保定",["一手從脖子下方繞過去，環住頭部，","讓牠的頭貼著你的胸口，咬不到人。","另一手從腹部下方往上托，不讓牠坐下。","狗的身體整個靠在你身上。","","掃描：六個部位都掃得到，但狗最容易閃躲。"]],
 "sit":["坐姿保定",["一手從脖子下方環住頭部，跟站姿一樣。","另一手環住後半身，不讓牠站起來。","讓牠的背和側面靠在你身上。","","掃描：六個部位都掃得到，比站姿穩定。"]],
 "lat":["側躺保定",["由兩個人合作，把狗側著放倒，不要硬摔。","一手前臂壓住頭頸，另一手前臂壓住髖部。","雙手抓住「靠桌面那一側」的前腳和後腳，","牠就翻不回來。隨時注意呼吸，別壓到氣管。","","掃描：最穩定，但壓在下面的那一側掃不到。"]],
 "muz":["比較兇的狗",["重點是扣住關節，不是比蠻力。","先用嘴套或綁嘴繩，再開始操作。","戴著嘴套時注意喘氣和體溫，用完立刻拿下。","還是無法控制，就由獸醫師評估鎮靜，不要硬來。","","遊戲中可以戴嘴套，狗就咬不傷人，但不能吃零食。"]]}
func teach(p: String) -> void:
	if _gate(func(): teach(p),p!="muz"): return
	if mode!="teach": spawn(3 if p=="muz" else 0); dog.skittish=0.; dog.fierce=0.
	mode="teach"; dog.held=true; var pp := "stand" if p=="muz" else p; dog.set_post(pp); owner_.set_stance("hold",pp); dog.muzzled=p=="muz"; dog.muzzle_mesh.visible=dog.muzzled
	card(TEACH[p][0],TEACH[p][1],[["站姿",func(): teach("stand")],["坐姿",func(): teach("sit")],["側躺",func(): teach("lat")],["嘴套",func(): teach("muz")],["返回",func(): mode="menu"; spawn(0); show_menu()]],["stand","sit","lat","muz"].find(p))
# 謝幕：致敬第一線人員
const THANKS := [["致敬第一線人員",46,Color(1,.90,.66)],["",10,Color.WHITE],["每一聲低吼、每一道抓痕、每一句風涼話，",24,Color(.93,.95,.94)],["都有人默默扛下來，再走向下一隻。",24,Color(.93,.95,.94)],["",12,Color.WHITE],["獻給",19,Color(.70,.80,.79)],["動物保護與動物防疫人員",25,Color(.93,.95,.94)],["獸醫師與獸醫助理",25,Color(.93,.95,.94)],["收容所照養員",25,Color(.93,.95,.94)],["巡迴注射工作人員與志工",25,Color(.93,.95,.94)],["",12,Color.WHITE],["因為有你們，走失的牠才有機會回家。",24,Color(1,.90,.66)],["辛苦了，謝謝你們。",24,Color(1,.90,.66)]]
func tribute() -> void:
	spawn(0); mode="end"; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE; dog.held=true; dog.set_post("sit"); owner_.set_stance("hold","sit")
	if menu: menu.queue_free()
	menu=Control.new(); menu.set_anchors_preset(Control.PRESET_FULL_RECT); ui.add_child(menu)
	var g := Gradient.new(); g.set_color(0,Color(.02,.03,.04,.94)); g.set_color(1,Color(.02,.03,.04,0.)); var gt := GradientTexture2D.new(); gt.gradient=g; gt.fill_from=Vector2(0,.62) if tall else Vector2(.30,0); gt.fill_to=Vector2(0,.24) if tall else Vector2(.72,0)
	var bg := TextureRect.new(); bg.texture=gt; bg.set_anchors_preset(Control.PRESET_FULL_RECT); bg.expand_mode=TextureRect.EXPAND_IGNORE_SIZE; bg.mouse_filter=Control.MOUSE_FILTER_IGNORE; menu.add_child(bg)
	var v := VBoxContainer.new(); v.add_theme_constant_override("separation",9); menu.add_child(v); cur_card=v; _lay_card.call_deferred(v)
	if touch: v.add_theme_constant_override("separation",3)
	var tw := menu.create_tween(); tw.tween_interval(.5)
	for x in THANKS:
		var l := lab(x[0],int(x[1]*((.92 if tall else .76) if touch else 1.)),x[2]); v.add_child(l)
		if x[0]=="": l.custom_minimum_size.y=x[1]*.3; continue
		l.modulate.a=0; tw.tween_property(l,"modulate:a",1.,.75); tw.tween_interval(.30)
	var sp := Control.new(); sp.custom_minimum_size.y=16; v.add_child(sp)
	var h := flow(14); v.add_child(h); h.modulate.a=0
	h.add_child(btn("再來一次",func(): hp=3; total_bites=0; results=[]; order_w=[]; start(0))); h.add_child(btn("回主選單",func(): spawn(0); show_menu(),false)); tw.tween_property(h,"modulate:a",1.,.6)
func _result() -> void:
	mode="result"; Input.mouse_mode=Input.MOUSE_MODE_VISIBLE; var r: Dictionary=results[-1]
	if hp<=0: card("今天先到這裡",["被咬三次，看診中止。","真的被咬：立刻用肥皂和清水沖洗傷口 15 分鐘，","再盡快就醫，由醫師評估破傷風與狂犬病暴露後處置。"],[["重新開始",func(): hp=3; total_bites=0; results=[]; order_w=[]; start(0)],["回主選單",func(): spawn(0); show_menu()]]); return
	var T0 := ["結果：%s" % r.why,"用時 %.0f 秒　　你被咬 %d 次　　飼主被咬 %d 次　　成功閃避 %d 次　　得分 %d" % [r.t,r.b,r.o,r.d,r.s]]
	if tall: T0[1]=T0[1].replace("　　成功","\n成功")
	if r.ok and chip>0: T0.append("晶片位移到「%s」，所以一定要全身掃。" % dog.spots()[chip][0])
	elif r.ok and chip<0: T0.append("確認沒有晶片，可以幫牠植入並登記了。")
	if r.o>0: T0.append("飼主被咬也要沖洗 15 分鐘並就醫，記得留下咬傷紀錄。")
	if not r.ok: T0.append("沒關係，下一隻再加油。")
	if level<CASES.size()-1: card(("%s 完成" if r.ok else "%s 沒掃成") % r.name,T0,[["下一隻："+CASES[level+1].name,func(): start(level+1)]])
	else:
		var T := []; var sum := 0
		for x in results: T.append("%s　　%s　　%.0f 秒　　%d 分" % [x.name,x.why,x.t,x.s]); sum+=x.s
		T.append("總分 %d　　%s" % [sum,"傳說級公務獸醫" if sum>4200 else ("熟練的掃描手" if sum>2800 else "狗狗還不太信任你")]); card("今日看診結束",T,[["謝幕",tribute],["再來一次",func(): hp=3; total_bites=0; results=[]; order_w=[]; start(0)],["回主選單",func(): spawn(0); show_menu()]])
