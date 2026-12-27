extends Control
var m: Node
var F: Font
var SB := {}
var tk := 0
func _ready() -> void: F=load("res://assets/font.otf"); set_anchors_preset(Control.PRESET_FULL_RECT); mouse_filter=Control.MOUSE_FILTER_IGNORE
func _process(_d: float) -> void:
	tk+=1
	if tk%2==0 or not m.qte.is_empty(): queue_redraw()
func panel(r: Rect2, c := Color(.04,.06,.07,.72)) -> void:
	var k := c.to_rgba32()
	if not SB.has(k):
		if SB.size()>160: SB.clear()
		var s := StyleBoxFlat.new(); s.bg_color=c; s.set_corner_radius_all(10); SB[k]=s
	draw_style_box(SB[k],r)
func touch_words(t: String) -> String: return t.replace("【E】","【抱住】").replace("【1】","【站姿】").replace("【右鍵】","【安撫】").replace("【F】","【零食】").replace("依序按 WASD 或方向鍵","照順序滑動螢幕，或點方向鍵")
func txt(p: Vector2, t: String, sz: int, c := Color(.94,.96,.95), al := HORIZONTAL_ALIGNMENT_LEFT, w := -1.) -> void:
	if m.touch: t=touch_words(t)
	draw_string(F,p+Vector2(1,2),t,al,w,sz,Color(0,0,0,.55)); draw_string(F,p,t,al,w,sz,c)
func say_box(bottom: float, t: String, sz: int, c: Color, bg: Color) -> float:
	# 直式用：自動換行、由下往上長，回傳上緣
	var W := get_viewport_rect().size.x; var ts := F.get_multiline_string_size(t,HORIZONTAL_ALIGNMENT_CENTER,W-72,sz); var y := bottom-ts.y-22
	if bg.a>0: panel(Rect2(W/2-ts.x/2-20,y,ts.x+40,ts.y+22),bg)
	draw_multiline_string(F,Vector2(37,y+11+F.get_ascent(sz)+2),t,HORIZONTAL_ALIGNMENT_CENTER,W-72,sz,-1,Color(0,0,0,.55*c.a)); draw_multiline_string(F,Vector2(36,y+11+F.get_ascent(sz)),t,HORIZONTAL_ALIGNMENT_CENTER,W-72,sz,-1,c); return y
func mid(y: float, t: String, sz: int, c: Color) -> void:
	if not m.tall: txt(Vector2(0,y),t,sz,c,HORIZONTAL_ALIGNMENT_CENTER,get_viewport_rect().size.x); return
	t=touch_words(t).replace("！","！\n").trim_suffix("\n").replace("按住【安撫】安撫","按住【安撫】"); var ln := 1
	for s in t.split("\n"): ln=maxi(ln,s.length())
	var W := get_viewport_rect().size.x; var z := clampi(int((W-52)/ln),26,mini(sz,38)) if sz>26 else sz; var q := Vector2(24,maxf(y,268.))
	draw_multiline_string_outline(F,q,t,HORIZONTAL_ALIGNMENT_CENTER,W-48,z,-1,7,Color(0,0,0,.6*c.a)); draw_multiline_string(F,q,t,HORIZONTAL_ALIGNMENT_CENTER,W-48,z,-1,c)
func bar(p: Vector2, w: float, v: float, c: Color, label: String, note: String) -> void:
	txt(p+Vector2(0,-8),label,19); txt(p+Vector2(0,-8),note,17,c.lightened(.3),HORIZONTAL_ALIGNMENT_RIGHT,w)
	panel(Rect2(p,Vector2(w,12)),Color(1,1,1,.14))
	if v>.02: panel(Rect2(p,Vector2(w*v,12)),c)
func _st(st: float) -> String: return ["放鬆","警戒","很緊張","快爆發"][mini(3,int(st*4))]
func _gr(g: float) -> String: return (("不想幫忙" if m.need>0 else "鬆手了！") if not m.dog.held else ("抱緊" if g>.6 else ("快抓不住" if g<.3 else "有點鬆")))
func _draw() -> void:
	var S := get_viewport_rect().size
	if m.flash>0:
		for i in 14: draw_rect(Rect2(Vector2.ONE*i*9,S-Vector2.ONE*i*18),Color(.75,.02,.02,m.flash*(1.-i/14.)*.75),false,10.)
		draw_rect(Rect2(Vector2.ZERO,S),Color(.6,0,0,m.flash*.22))
	if m.mode!="play": return
	if not m.qte.is_empty(): _qte(S); return
	var c: Dictionary=m.case_
	if m.tall:
		panel(Rect2(14,14,352,112)); txt(Vector2(32,50),"%s" % c.name,28); txt(Vector2(32,50),"%d / %d" % [m.level+1,m.CASES.size()],19,Color(.7,.8,.8),HORIZONTAL_ALIGNMENT_RIGHT,316)
		txt(Vector2(32,79),c.breed,19,Color(.75,.85,.85)); txt(Vector2(32,111),"「%s」" % c.note,18,Color(1,.88,.6))
		panel(Rect2(376,26,94,58)); txt(Vector2(376,67),"%d:%02d" % [int(ceil(m.left))/60,int(ceil(m.left))%60],32,Color.WHITE if m.left>15 else Color(1,.4,.3),HORIZONTAL_ALIGNMENT_CENTER,94)
		panel(Rect2(14,134,S.x-28,92)); var bw := (S.x-28-54)/2; var ss: float=m.dog.stress; var gg: float=m.dog.grip if m.dog.held else 0.
		bar(Vector2(32,172),bw,ss,Color(.35,.75,.5).lerp(Color(.95,.3,.2),ss),"狗狗緊張度",_st(ss)); bar(Vector2(50+bw,172),bw,gg,Color(.95,.45,.2).lerp(Color(.35,.65,.9),gg),"飼主保定",_gr(gg))
		txt(Vector2(32,213),"手部 "+"●".repeat(m.hp)+"○".repeat(3-m.hp)+"　零食 %d" % m.treats,18,Color(1,.8,.75)); txt(Vector2(50+bw,213),"%s%s　%s" % [m.POSTN[m.dog.post],"・嘴套" if m.dog.muzzled else "",m.ENVN[m.env]],18,Color(.75,.9,.9))
	else:
		panel(Rect2(24,22,372,132)); txt(Vector2(44,60),"%s" % c.name,30); txt(Vector2(44,60),"%d / %d" % [m.level+1,m.CASES.size()],20,Color(.7,.8,.8),HORIZONTAL_ALIGNMENT_RIGHT,332)
		txt(Vector2(44,92),c.breed,20,Color(.75,.85,.85)); txt(Vector2(44,130),"「%s」" % c.note,19,Color(1,.88,.6))
		var tc := Color.WHITE if m.left>15 else Color(1,.4,.3)
		panel(Rect2(S.x/2-70,22,140,58)); txt(Vector2(S.x/2-70,64),"%d:%02d" % [int(ceil(m.left))/60,int(ceil(m.left))%60],36,tc,HORIZONTAL_ALIGNMENT_CENTER,140)
		panel(Rect2(S.x-326,22,302,180))
		var st: float=m.dog.stress; bar(Vector2(S.x-304,66),258,st,Color(.35,.75,.5).lerp(Color(.95,.3,.2),st),"狗狗緊張度",_st(st))
		var g: float=m.dog.grip if m.dog.held else 0.; bar(Vector2(S.x-304,118),258,g,Color(.95,.45,.2).lerp(Color(.35,.65,.9),g),"飼主保定",_gr(g))
		txt(Vector2(S.x-304,158),"手部 "+"●".repeat(m.hp)+"○".repeat(3-m.hp)+"　　零食 %d" % m.treats,18,Color(1,.8,.75))
		txt(Vector2(S.x-304,190),"%s%s　%s" % [m.POSTN[m.dog.post],"・嘴套" if m.dog.muzzled else "",m.ENVN[m.env]],18,Color(.75,.9,.9))
	# coverage map
	if m.tall: draw_set_transform(Vector2(-4,S.y-92-.74*S.y),0.,Vector2(.74,.74))
	var o := Vector2(40,S.y-196); panel(Rect2(24,S.y-228,330,204)); txt(Vector2(42,S.y-198),"掃描範圍 %d / 6" % m.covered(),19)
	var dc := Color(.8,.85,.85,.26); var q := o+Vector2(0,10)
	draw_circle(q+Vector2(44,75),20,dc); draw_circle(q+Vector2(22,75),11,dc); draw_rect(Rect2(q+Vector2(50,60),Vector2(40,30)),dc); draw_circle(q+Vector2(115,75),35,dc); draw_rect(Rect2(q+Vector2(115,42),Vector2(110,66)),dc); draw_circle(q+Vector2(225,75),32,dc); draw_line(q+Vector2(250,75),q+Vector2(290,64),dc,8)
	var pp := [Vector2(118,75),Vector2(118,100),Vector2(118,50),Vector2(76,88),Vector2(170,75),Vector2(222,75)]
	for i in 6:
		var v: float=m.cover[i]; var col := Color(.3,.9,.55) if v>=1. else Color(1,1,1,.35)
		draw_circle(q+pp[i],8,Color(0,0,0,.4)); draw_arc(q+pp[i],9,-PI/2,-PI/2+TAU*maxf(v,.001),20,col,4.)
		if v>=1.: draw_circle(q+pp[i],5,col)
		if i==m.near_i and v<1.: draw_circle(q+pp[i],6,Color(1,.85,.35)); draw_arc(q+pp[i],15+2.*sin(m.time*8),0,TAU,24,Color(1,.85,.35,.9),2.5)
	txt(Vector2(42,S.y-36),"往上推過狗背，可掃到另一側",14,Color(.7,.75,.75))
	draw_set_transform(Vector2.ZERO)
	var ks := ["左鍵 掃描　右鍵 安撫　空白 縮手　F 零食　M 嘴套　N 判定無晶片","E 拜託飼主抱住　1 站姿　2 坐姿　3 側躺　A/D 移動　WASD 閃咬"]
	if not m.touch: panel(Rect2(S.x-590,S.y-84,566,62))
	for i in (0 if m.touch else 2): txt(Vector2(S.x-574,S.y-58+i*26),ks[i],17,Color(.85,.9,.9))
	if m.tall:
		var y := S.y-346.
		if m.say_t>0: var sa: float=clampf(m.say_t*2,0,1); y=say_box(y,m.say,24,Color(1,.97,.88,sa),Color(.03,.04,.05,.78*sa))-2
		if m.thought_t>0 and m.thought_t<3.2: say_box(y,"（%s）" % m.thought,19,Color(.75,.88,1,clampf(m.thought_t*2,0,1)),Color(0,0,0,0))
	else:
		if m.say_t>0:
			var a: float=clampf(m.say_t*2,0,1); var w := F.get_string_size(m.say,HORIZONTAL_ALIGNMENT_LEFT,-1,26).x; panel(Rect2(S.x/2-w/2-24,S.y-162,w+48,52),Color(.03,.04,.05,.78*a)); txt(Vector2(S.x/2-w/2,S.y-127),m.say,26,Color(1,.97,.88,a))
		if m.thought_t>0 and m.thought_t<3.2:
			var ta: float=clampf(m.thought_t*2,0,1); txt(Vector2(0,S.y-178),"（%s）" % m.thought,20,Color(.75,.88,1,ta),HORIZONTAL_ALIGNMENT_CENTER,S.x)
	if m.muzzle_t>0: mid(S.y*.25,"戴嘴套中……%d%%" % int(100-m.muzzle_t/2.4*100),30,Color(.8,.95,1))
	if m.dog.state=="warn" and m.dog.tgt=="owner":
		mid(S.y*.25,"牠盯上飼主了！按住【右鍵】安撫，或【F】給零食",38,Color(1,.55,.2,.75+.25*sin(m.time*24)))
	elif m.dog.state=="warn":
		var pu: float=.75+.25*sin(m.time*24); mid(S.y*.25,"低吼！準備閃避",44,Color(1,.32,.2,pu))
	elif not m.dog.held and m.rehold<=0: mid(S.y*.25,("飼主不想幫忙，按【E】繼續拜託" if m.need>0 else "飼主鬆手了！按【E】請飼主重新抱緊"),32,Color(1,.8,.35))
	if m.dog.lat>.5 and m.cover[2]<1. and m.covered()>=5: mid(S.y*.32,"剩下的部位壓在下面，按【1】換站姿再掃",24,Color(.8,.95,1))
	elif m.toofast>0: mid(S.y*.32,"移動太快，讀不到",26,Color(1,.85,.4,m.toofast))

# 閃咬 QTE 畫面
func _qte(S: Vector2) -> void:
	var Q: Dictionary=m.qte; var c := Vector2(S.x/2,S.y*.74) if not m.touch else (Vector2((S.x-290)/2,S.y*.66) if not m.tall else Vector2(S.x/2,S.y-462)); var n: int=Q.keys.size(); var u := 104. if not m.touch else 82.; var fr: float=clampf(Q.t/Q.T,0,1); var x0: float = c.x-(n-1)*(u+16)/2+sin(m.time*70)*9*m.qflash
	draw_rect(Rect2(0,0,S.x,S.y*.09),Color(0,0,0,.85)); draw_rect(Rect2(0,S.y*.91,S.x,S.y*.09),Color(0,0,0,.85))
	var owner_q: bool=Q.who=="owner"
	var pw: float=maxf(n*(u+16),560)+68 if not m.tall else S.x-28
	panel(Rect2(c.x-pw/2,c.y-162,pw,u+212),Color(.02,.03,.04,.62))
	txt(Vector2(0,c.y-104),"牠要咬飼主！幫忙拉開" if owner_q else "閃開！",50 if not m.tall else 44,Color(1,.36,.24) if not owner_q else Color(1,.66,.25),HORIZONTAL_ALIGNMENT_CENTER,c.x*2)
	for i in n:
		var p := Vector2(x0+i*(u+16),c.y); var done: bool=i<Q.i; var cur: bool=i==Q.i; var s := u*(1.12+.04*sin(m.time*14) if cur else 1.)
		var bg := Color(.12,.55,.40,.95) if done else (Color(.96,.95,.90,.97) if cur else Color(.07,.09,.10,.86))
		if cur and m.qflash>0: bg=bg.lerp(Color(.9,.15,.1),m.qflash)
		var sb := StyleBoxFlat.new(); sb.bg_color=bg; sb.set_corner_radius_all(14); draw_style_box(sb,Rect2(p-Vector2(s,s)/2,Vector2(s,s)))
		var ink := Color(.08,.1,.11) if cur else Color(.95,.97,.96,.95 if done else .75); var a: float=[-PI/2,0.,PI/2,PI][Q.keys[i]]; var o := p+Vector2(0,-10); var P := PackedVector2Array()
		for v in [Vector2(28,0),Vector2(2,-25),Vector2(2,-10),Vector2(-26,-10),Vector2(-26,10),Vector2(2,10),Vector2(2,25)]: P.append(o+v.rotated(a))
		draw_colored_polygon(P,ink)
		if not m.touch: draw_string(F,p+Vector2(-s/2,s/2-9),["W","D","S","A"][Q.keys[i]],HORIZONTAL_ALIGNMENT_CENTER,s,19,Color(ink,.8))
	var w := 460.; var b := Vector2(c.x-w/2,c.y+u*.5+30); panel(Rect2(b,Vector2(w,14)),Color(1,1,1,.18)); panel(Rect2(b,Vector2(maxf(w*fr,4),14)),Color(.98,.80,.30) if fr>.35 else Color(1,.3,.2))
	txt(Vector2(0,b.y+44),"依序按 WASD 或方向鍵　　失誤 %d / 3" % Q.err,20,Color(.92,.94,.94),HORIZONTAL_ALIGNMENT_CENTER,c.x*2)
