extends Control
var m: Node
func _process(_d: float) -> void: queue_redraw()
func _draw() -> void:
	var F: Font=load("res://assets/font.otf"); draw_rect(Rect2(0,0,320,260),Color(.60,.70,.52)); var k := Color(.05,.09,.05)
	if m.chip_id!="":
		draw_string(F,Vector2(16,50),"ID FOUND",0,-1,34,k); draw_string(F,Vector2(14,125),m.chip_id.substr(0,8),0,-1,54,k); draw_string(F,Vector2(14,190),m.chip_id.substr(8),0,-1,54,k); draw_string(F,Vector2(16,240),"FDX-B 134.2 kHz",0,-1,28,k)
	elif m.scanning:
		draw_string(F,Vector2(16,60),"SCANNING"+".".repeat(int(m.time*4)%4),0,-1,38,k); draw_rect(Rect2(18,100,284,44),k,false,4); draw_rect(Rect2(24,106,272*fmod(m.time*.9,1.),32),Color(k,.75)); draw_string(F,Vector2(16,210),"134.2 kHz",0,-1,34,k)
	else: draw_string(F,Vector2(16,110),"READY",0,-1,64,k); draw_string(F,Vector2(16,180),"HOLD TO SCAN",0,-1,32,k)
