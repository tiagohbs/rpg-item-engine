extends Control

const API_BASE = "http://127.0.0.1:8000"

var items_data = []
var grid_node: GridContainer
var overlay_node: ColorRect
var modal_node: Panel
var modal_content_node: VBoxContainer
var status_node: Label

const RARITY_COLORS = {
	"Comum":    Color(0.63, 0.63, 0.63),
	"Incomum":  Color(0.30, 0.69, 0.31),
	"Raro":     Color(0.13, 0.59, 0.95),
	"Épico":    Color(0.61, 0.15, 0.69),
	"Lendário": Color(1.00, 0.60, 0.00)
}

func _ready():
	build_ui()
	load_items()

func build_ui():
	var bg = ColorRect.new()
	bg.color = Color(0.165, 0.102, 0.055)
	bg.set_anchors_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var margin = MarginContainer.new()
	margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	margin.add_theme_constant_override("margin_top", 32)
	margin.add_theme_constant_override("margin_left", 40)
	margin.add_theme_constant_override("margin_right", 40)
	margin.add_theme_constant_override("margin_bottom", 32)
	add_child(margin)

	var main = VBoxContainer.new()
	main.add_theme_constant_override("separation", 16)
	margin.add_child(main)

	var title = Label.new()
	title.text = "Grimório de Inventário"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 28)
	title.add_theme_color_override("font_color", Color(0.784, 0.659, 0.298))
	main.add_child(title)

	var subtitle = Label.new()
	subtitle.text = "RPG Item Engine — Forja & Memória"
	subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	subtitle.add_theme_font_size_override("font_size", 13)
	subtitle.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
	main.add_child(subtitle)

	var filter_box = HBoxContainer.new()
	filter_box.alignment = BoxContainer.ALIGNMENT_CENTER
	filter_box.add_theme_constant_override("separation", 8)
	main.add_child(filter_box)

	for rarity in ["Todos", "Comum", "Incomum", "Raro", "Épico", "Lendário"]:
		var btn = Button.new()
		btn.text = rarity
		btn.custom_minimum_size = Vector2(90, 32)
		btn.pressed.connect(_on_filter_pressed.bind(rarity))
		filter_box.add_child(btn)

	var scroll = ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	main.add_child(scroll)

	grid_node = GridContainer.new()
	grid_node.columns = 4
	grid_node.add_theme_constant_override("h_separation", 16)
	grid_node.add_theme_constant_override("v_separation", 16)
	grid_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(grid_node)

	status_node = Label.new()
	status_node.text = "Conectando..."
	status_node.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status_node.add_theme_font_size_override("font_size", 12)
	status_node.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
	main.add_child(status_node)

	overlay_node = ColorRect.new()
	overlay_node.color = Color(0, 0, 0, 0.8)
	overlay_node.set_anchors_preset(Control.PRESET_FULL_RECT)
	overlay_node.visible = false
	overlay_node.mouse_filter = Control.MOUSE_FILTER_STOP
	overlay_node.gui_input.connect(_on_overlay_input)
	add_child(overlay_node)

	modal_node = Panel.new()
	modal_node.custom_minimum_size = Vector2(680, 520)
	modal_node.set_anchors_preset(Control.PRESET_CENTER)
	modal_node.position -= Vector2(340, 260)
	modal_node.visible = false
	add_child(modal_node)

	var close_btn = Button.new()
	close_btn.text = "✕"
	close_btn.position = Vector2(640, 8)
	close_btn.custom_minimum_size = Vector2(32, 32)
	close_btn.pressed.connect(close_modal)
	modal_node.add_child(close_btn)

	var modal_margin = MarginContainer.new()
	modal_margin.set_anchors_preset(Control.PRESET_FULL_RECT)
	modal_margin.add_theme_constant_override("margin_top", 16)
	modal_margin.add_theme_constant_override("margin_left", 16)
	modal_margin.add_theme_constant_override("margin_right", 16)
	modal_margin.add_theme_constant_override("margin_bottom", 16)
	modal_node.add_child(modal_margin)

	var modal_scroll = ScrollContainer.new()
	modal_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	modal_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	modal_margin.add_child(modal_scroll)

	modal_content_node = VBoxContainer.new()
	modal_content_node.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	modal_content_node.add_theme_constant_override("separation", 8)
	modal_scroll.add_child(modal_content_node)


func load_items(rarity_filter = null):
	set_status("Carregando itens...")
	var url = API_BASE + "/items"
	if rarity_filter and rarity_filter != "Todos":
		url += "?rarity=" + rarity_filter.uri_encode()
	var http = HTTPRequest.new()
	add_child(http)
	http.request_completed.connect(_on_items_loaded.bind(http))
	await get_tree().process_frame
	http.request(url)


func _on_items_loaded(_result, response_code, _headers, body, http):
	http.queue_free()
	if response_code != 200:
		set_status("❌ Erro ao conectar ao servidor")
		return
	var json = JSON.new()
	json.parse(body.get_string_from_utf8())
	var data = json.get_data()
	items_data = data.get("items", [])
	set_status("%d itens encontrados" % items_data.size())
	render_grid()


func render_grid():
	for child in grid_node.get_children():
		child.queue_free()
	if items_data.is_empty():
		var empty = Label.new()
		empty.text = "Nenhum item encontrado."
		empty.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
		grid_node.add_child(empty)
		return
	for item in items_data:
		grid_node.add_child(build_item_card(item))


func build_item_card(item: Dictionary) -> Control:
	print("Item:", item.get("name", "sem nome"), " | image_url:", item.get("image_url", ""))
	var rarity = item.get("rarity", "Comum")
	var rarity_color = RARITY_COLORS.get(rarity, Color.WHITE)

	var card = PanelContainer.new()
	card.custom_minimum_size = Vector2(200, 260)

	var style = StyleBoxFlat.new()
	style.bg_color = Color(0.239, 0.145, 0.063)
	style.border_color = rarity_color
	style.set_border_width_all(2)
	style.set_corner_radius_all(4)
	card.add_theme_stylebox_override("panel", style)

	var vbox = VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 4)
	card.add_child(vbox)

	var img_container = ColorRect.new()
	img_container.custom_minimum_size = Vector2(200, 160)
	img_container.color = Color(0.1, 0.06, 0.03)
	vbox.add_child(img_container)

	var icon = Label.new()
	icon.text = "⚔"
	icon.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	icon.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	icon.set_anchors_preset(Control.PRESET_FULL_RECT)
	icon.add_theme_font_size_override("font_size", 32)
	icon.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
	img_container.add_child(icon)

	# Carregar imagem via image_url da API
	var image_url = item.get("image_url", "")
	if image_url != "" and image_url != null:
		var texture_rect = TextureRect.new()
		texture_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		texture_rect.expand_mode = TextureRect.EXPAND_FIT_WIDTH_PROPORTIONAL
		texture_rect.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
		img_container.add_child(texture_rect)
		load_image_async(image_url, texture_rect, icon)

	var info_margin = MarginContainer.new()
	info_margin.add_theme_constant_override("margin_left", 8)
	info_margin.add_theme_constant_override("margin_right", 8)
	info_margin.add_theme_constant_override("margin_bottom", 8)
	vbox.add_child(info_margin)

	var info = VBoxContainer.new()
	info.add_theme_constant_override("separation", 2)
	info_margin.add_child(info)

	var name_label = Label.new()
	name_label.text = item.get("name", "Item")
	name_label.add_theme_font_size_override("font_size", 11)
	name_label.add_theme_color_override("font_color", Color(0.910, 0.835, 0.690))
	name_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	info.add_child(name_label)

	var meta = HBoxContainer.new()
	info.add_child(meta)

	var type_label = Label.new()
	type_label.text = item.get("item_type", "")
	type_label.add_theme_font_size_override("font_size", 10)
	type_label.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
	type_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	meta.add_child(type_label)

	var rarity_label = Label.new()
	rarity_label.text = rarity
	rarity_label.add_theme_font_size_override("font_size", 10)
	rarity_label.add_theme_color_override("font_color", rarity_color)
	meta.add_child(rarity_label)

	var btn = Button.new()
	btn.set_anchors_preset(Control.PRESET_FULL_RECT)
	btn.flat = true
	btn.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	btn.pressed.connect(open_modal.bind(item.get("id", "")))
	card.add_child(btn)

	return card


func load_image_async(url: String, texture_rect: TextureRect, icon: Label):
	var http = HTTPRequest.new()
	add_child(http)
	http.timeout = 15
	http.request_completed.connect(_on_image_loaded.bind(http, texture_rect, icon))
	http.request(url)


func _on_image_loaded(_result, response_code, _headers, body, http, texture_rect, icon):
	http.queue_free()
	print("Image response:", response_code, " | bytes:", body.size())
	if response_code != 200 or not is_instance_valid(texture_rect):
		return

	var img = Image.new()
	var load_err = img.load_png_from_buffer(body)
	print("PNG result:", load_err)
	if load_err != OK:
		load_err = img.load_jpg_from_buffer(body)
		print("JPG result:", load_err)
	if load_err != OK:
		print("❌ Falha ao decodificar imagem")
		return

	texture_rect.texture = ImageTexture.create_from_image(img)
	print("✅ Imagem ok")
	if is_instance_valid(icon):
		icon.visible = false


func open_modal(item_id: String):
	if item_id.is_empty():
		return
	for child in modal_content_node.get_children():
		child.queue_free()
	var loading = Label.new()
	loading.text = "Carregando..."
	loading.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	modal_content_node.add_child(loading)
	overlay_node.visible = true
	modal_node.visible = true

	var http = HTTPRequest.new()
	add_child(http)
	http.request_completed.connect(_on_item_detail_loaded.bind(http))
	http.request(API_BASE + "/items/" + item_id)


func _on_item_detail_loaded(_result, response_code, _headers, body, http):
	http.queue_free()
	if response_code != 200:
		print("Erro ao carregar item:", response_code)
		return
	var json = JSON.new()
	json.parse(body.get_string_from_utf8())
	render_modal(json.get_data())


func render_modal(data: Dictionary):
	for child in modal_content_node.get_children():
		child.queue_free()

	var item = data.get("item", {})
	var prov = data.get("provenance", {})
	var mem = data.get("combat_memory", {})
	var rarity = item.get("rarity", "Comum")
	var rarity_color = RARITY_COLORS.get(rarity, Color.WHITE)

	# Raridade e tipo
	var rarity_lbl = Label.new()
	rarity_lbl.text = rarity + " · " + item.get("item_type", "")
	rarity_lbl.add_theme_font_size_override("font_size", 11)
	rarity_lbl.add_theme_color_override("font_color", rarity_color)
	modal_content_node.add_child(rarity_lbl)

	# Nome
	var name_lbl = Label.new()
	name_lbl.text = item.get("name", "")
	name_lbl.add_theme_font_size_override("font_size", 20)
	name_lbl.add_theme_color_override("font_color", Color(0.910, 0.835, 0.690))
	name_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	modal_content_node.add_child(name_lbl)

	# Descrição
	var desc = Label.new()
	desc.text = item.get("description", "")
	desc.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	desc.add_theme_font_size_override("font_size", 12)
	desc.add_theme_color_override("font_color", Color(0.769, 0.659, 0.510))
	modal_content_node.add_child(desc)

	# Atributos
	add_modal_separator("Atributos")
	var attrs = item.get("attributes", {})
	var attr_grid = GridContainer.new()
	attr_grid.columns = 2
	attr_grid.add_theme_constant_override("h_separation", 16)
	attr_grid.add_theme_constant_override("v_separation", 4)
	modal_content_node.add_child(attr_grid)

	for key in attrs:
		if not str(key).begins_with("especial"):
			var k = Label.new()
			k.text = str(key).capitalize()
			k.add_theme_font_size_override("font_size", 11)
			k.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
			attr_grid.add_child(k)
			var v = Label.new()
			v.text = str(attrs[key])
			v.add_theme_font_size_override("font_size", 11)
			v.add_theme_color_override("font_color", Color(0.784, 0.659, 0.298))
			attr_grid.add_child(v)

	# Atributos especiais
	var specials = []
	for key in attrs:
		if str(key).begins_with("especial"):
			specials.append(attrs[key])
	if not specials.is_empty():
		add_modal_separator("Atributos Especiais")
		for s in specials:
			var sp = Label.new()
			sp.text = "★ " + str(s)
			sp.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			sp.add_theme_font_size_override("font_size", 11)
			sp.add_theme_color_override("font_color", Color(0.769, 0.510, 0.878))
			modal_content_node.add_child(sp)

	# Memória de Combate
	add_modal_separator("Memória de Combate")
	add_modal_row("Alvo", str(mem.get("target", "—")))
	add_modal_row("Estágio", str(mem.get("stage", "Latente")))
	add_modal_row("Abates", str(mem.get("kill_count", 0)))
	add_modal_row("Bônus", "+" + str(mem.get("bonus_percent", 0)) + "%")

	# Proveniência
	add_modal_separator("Proveniência")
	add_modal_row("Fonte", str(prov.get("source", "—")))
	if prov.get("creator_name"):
		add_modal_row("Criador", str(prov["creator_name"]))
	if prov.get("location"):
		add_modal_row("Local", str(prov["location"]))
	if prov.get("world_date"):
		add_modal_row("Data", str(prov["world_date"]))


func add_modal_separator(title: String):
	var sep = Label.new()
	sep.text = "— " + title + " —"
	sep.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	sep.add_theme_font_size_override("font_size", 11)
	sep.add_theme_color_override("font_color", Color(0.784, 0.659, 0.298))
	modal_content_node.add_child(sep)


func add_modal_row(label: String, value: String):
	var row = HBoxContainer.new()
	modal_content_node.add_child(row)
	var lbl = Label.new()
	lbl.text = label + ":"
	lbl.custom_minimum_size = Vector2(100, 0)
	lbl.add_theme_font_size_override("font_size", 11)
	lbl.add_theme_color_override("font_color", Color(0.545, 0.455, 0.333))
	row.add_child(lbl)
	var val = Label.new()
	val.text = value
	val.add_theme_font_size_override("font_size", 11)
	val.add_theme_color_override("font_color", Color(0.910, 0.835, 0.690))
	val.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	val.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(val)


func close_modal():
	overlay_node.visible = false
	modal_node.visible = false


func _on_overlay_input(event):
	if event is InputEventMouseButton and event.pressed:
		close_modal()


func _on_filter_pressed(rarity: String):
	if rarity == "Todos":
		load_items()
	else:
		load_items(rarity)


func set_status(text: String):
	if status_node:
		status_node.text = text
