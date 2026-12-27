extends Control
# 手機觸控：手指拖曳 = 移動掃描器並掃描；右側按鈕；QTE 可滑動或點方向鍵
var m: Node
var F: Font
var held := {}   # 手指編號 -> 角色
var start := {}  # 手指編號 -> 起點
var flash := {}
func _ready() -> void: F=load("res://assets/font.otf"); set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter=Control.MOUSE_FILTER_IGNORE
func _process(dt: float) -> void:
	for k in flash.keys():
		flash[k]-=dt*4
		if flash[k]<=0: flash.erase(k)
	if m.mode!="play" and not held.is_empty(): held.clear()
	queue_redraw()
func has(role: String) -> bool: return held.values().has(role)
func buttons() -> Array:
	var S := get_viewport_rect().size
	if not m.qte.is_empty():
		var c := Vector2(S.x-158,S.y-168) if not m.tall else Vector2(S.x/2,S.y-166)
		var g := 88. if not m.tall else 98.; var br := 46. if not m.tall else 54.
		return [["q0","",c+Vector2(0,-g),br],["q1","",c+Vector2(g,0),br],["q2","",c+Vector2(0,g),br],["q3","",c+Vector2(-g,0),br]]
	var px := 420. if not m.tall else 54.; var pg := 84. if not m.tall else 80.
	return [["pet","安撫",Vector2(S.x-78,S.y-78),56.],["back","縮手",Vector2(S.x-196,S.y-62),46.],["hold","抱住",Vector2(S.x-70,S.y-196),48.],["treat","零食",Vector2(S.x-176,S.y-166),38.],["muz","嘴套",Vector2(S.x-60,S.y-296),38.],["none","無晶片",Vector2(S.x-154,S.y-258),38.],
		["stand","站姿",Vector2(px+pg*0,S.y-50),36.],["sit","坐姿",Vector2(px+pg*1,S.y-50),36.],["lat","側躺",Vector2(px+pg*2,S.y-50),36.],["pause","暫停",Vector2(S.x/2+112,50) if not m.tall else Vector2(S.x-46,56),30.]]
func handle(ev: InputEvent) -> void:
	if ev is InputEventScreenTouch:
		if ev.pressed:
			start[ev.index]=ev.position
			for b in buttons():
				if ev.position.distance_to(b[2])<b[3]*1.14:
					held[ev.index]=b[0]; flash[b[0]]=1.; _tap(b[0]); return
			held[ev.index]="swipe" if not m.qte.is_empty() else "drag"
		else:
			if held.get(ev.index,"")=="swipe" and not m.qte.is_empty(): _swipe(ev.position-start.get(ev.index,ev.position),ev.index)
			held.erase(ev.index); start.erase(ev.index)
	elif ev is InputEventScreenDrag:
		var r: String=held.get(ev.index,"")
		if r=="drag" and m.qte.is_empty():
			m.cur=m.clamp_cur(m.cur+ev.relative*1.2)
		elif not m.qte.is_empty() and r in ["swipe","drag"]:
			if r=="drag": held[ev.index]="swipe"; start[ev.index]=ev.position
			_swipe(ev.position-start[ev.index],ev.index)
func _swipe(d: Vector2, idx: int) -> void:
	if d.length()<46: return
	var k := (1 if d.x>0 else 3) if absf(d.x)>absf(d.y) else (2 if d.y>0 else 0)
	flash["q%d" % k]=1.; held[idx]="used"; m.qte_key(k)
func _tap(r: String) -> void:
	if r.begins_with("q"): m.qte_key(int(r[1])); return
	if r=="pause": m.pause_game(); return
	if m.done_t>0: return
	match r:
		"hold": m.ask_hold()
		"treat": m.treat()
		"muz": m.muzzle()
		"none": m.declare_none()
		"stand","sit","lat": m.ask_post(r)
func _draw() -> void:
	if m.mode!="play" or m.done_t>0: return
	for b in buttons():
		var on: bool=has(b[0]) or flash.has(b[0]); var sel: bool=b[0]==m.dog.post and m.dog.held; var hot: bool=b[0]=="hold" and not m.dog.held or b[0]=="pet" and m.dog.state=="warn" and m.dog.tgt=="owner"
		var bg := Color(.04,.07,.08,.66)
		if sel: bg=Color(.07,.45,.44,.85)
		if hot: bg=Color(.80,.48,.10,.72+.18*sin(m.time*9))
		if on: bg=Color(.12,.62,.58,.95)
		draw_circle(b[2],b[3],bg); draw_arc(b[2],b[3],0,TAU,40,Color(1,1,1,.42),2.,true)
		if b[0].begins_with("q"):
			var a: float=[-PI/2,0.,PI/2,PI][int(b[0][1])]; var P := PackedVector2Array()
			for v in [Vector2(26,0),Vector2(0,-24),Vector2(0,-9),Vector2(-24,-9),Vector2(-24,9),Vector2(0,9),Vector2(0,24)]: P.append(b[2]+v.rotated(a))
			draw_colored_polygon(P,Color(1,1,1,.95))
		else:
			var fs := 22 if b[3]>44 else (17 if b[1].length()<3 else 16)
			if b[0]=="pause": fs=16
			draw_string(F,b[2]+Vector2(-b[3],fs*.36),b[1],HORIZONTAL_ALIGNMENT_CENTER,b[3]*2,fs,Color(1,1,1,.96))
