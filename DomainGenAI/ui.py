import flet as ft
from core import FinanceRAG

async def main_ui(page: ft.Page):
    # --- Bloomberg Terminal Aesthetic ---
    page.title = "FinSight AI - Executive Terminal"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0
    page.window.width = 1150
    page.window.height = 800
    page.bgcolor = "#050505" # Pitch Black
    
    # Initialize our Backend Engine
    rag_engine = FinanceRAG()
    
    # --- Sidebar UI (Control Panel) ---
    api_key_input = ft.TextField(
        label="Enter Access Key", 
        password=True, 
        can_reveal_password=True,
        border_color="#333333", 
        focused_border_color=ft.Colors.TEAL_400,
        height=50,
        text_size=13
    )
    
    uploaded_files_list = ft.Column(spacing=8)
    processing_status = ft.Text("SYSTEM READY", color=ft.Colors.TEAL_400, size=11, weight=ft.FontWeight.W_900)

    async def open_file_picker(e):
        api_key = api_key_input.value
        if not api_key:
            processing_status.value = "ERR: NO API KEY DETECTED"
            processing_status.color = ft.Colors.RED_ACCENT
            page.update()
            return

        files = await ft.FilePicker().pick_files(allow_multiple=True, allowed_extensions=["pdf"])
        if files:
            processing_status.value = "INGESTING FINANCIAL DATA..."
            processing_status.color = ft.Colors.AMBER_400
            page.update()

            paths = [f.path for f in files if f.path]
            success, msg = rag_engine.process_pdfs(paths, api_key)
            
            if success:
                for f in files:
                    uploaded_files_list.controls.append(
                        ft.Container(
                            content=ft.Row([
                                ft.Icon(ft.Icons.INSERT_CHART_OUTLINED, color=ft.Colors.TEAL_400, size=18),
                                ft.Text(f.name, size=11, color=ft.Colors.WHITE70, overflow=ft.TextOverflow.ELLIPSIS, expand=True)
                            ]), padding=10, bgcolor="#0A0A0A", border=ft.border.all(1, "#1A1A1A"), border_radius=4
                        )
                    )
                processing_status.color = ft.Colors.TEAL_400
            else:
                processing_status.color = ft.Colors.RED_ACCENT
                
            processing_status.value = msg.upper()
            page.update()

    upload_btn = ft.Container(
        content=ft.Row([
            ft.Icon(ft.Icons.ADD_TO_DRIVE, color=ft.Colors.BLACK, size=18),
            ft.Text("INGEST REPORTS", weight=ft.FontWeight.W_800, color=ft.Colors.BLACK, size=12)
        ], alignment=ft.MainAxisAlignment.CENTER),
        bgcolor=ft.Colors.TEAL_400, padding=12, border_radius=4, ink=True, on_click=open_file_picker
    )

    sidebar = ft.Container(
        width=300, bgcolor="#0A0A0A", padding=20,
        border=ft.border.only(right=ft.border.BorderSide(1, "#1A1A1A")),
        content=ft.Column([
            ft.Text("FINSIGHT AI", size=20, weight=ft.FontWeight.W_900, color=ft.Colors.TEAL_400),
            ft.Text("EXECUTIVE TERMINAL v1.0", size=10, color=ft.Colors.WHITE54),
            ft.Divider(height=20, color="#1A1A1A"),
            api_key_input, 
            ft.Container(height=10),
            upload_btn, 
            ft.Container(height=5),
            processing_status,
            ft.Divider(height=20, color="#1A1A1A"),
            ft.Text("ACTIVE DATA SOURCES:", size=11, weight=ft.FontWeight.W_700, color=ft.Colors.WHITE54),
            uploaded_files_list
        ])
    )

    # --- Chat Interface (Terminal Output) ---
    chat_history = ft.ListView(expand=True, spacing=10, auto_scroll=True, padding=20)

    def add_message(sender: str, text: str, is_user: bool):
        bg_color = "#111111" if is_user else "transparent"
        border_color = "#333333" if is_user else ft.Colors.TEAL_900
        text_color = ft.Colors.WHITE if is_user else ft.Colors.TEAL_100
        
        chat_history.controls.append(
            ft.Container(
                content=ft.Column([
                    ft.Text(f"> {sender.upper()}", size=10, weight=ft.FontWeight.W_900, color=ft.Colors.WHITE54),
                    ft.Text(text, color=text_color, size=14, selectable=True)
                ]),
                bgcolor=bg_color, padding=15, border_radius=4,
                border=ft.border.all(1, border_color)
            )
        )
        page.update()

    add_message("System", "Secure connection established. Awaiting financial queries...", is_user=False)

    def handle_submit(e):
        user_text = prompt_input.value
        api_key = api_key_input.value
        if not user_text: return
        
        add_message("User", user_text, is_user=True)
        prompt_input.value = ""
        page.update()

        # Call the backend
        answer = rag_engine.ask_question(user_text, api_key)
        add_message("FinSight Model", answer, is_user=False)

    prompt_input = ft.TextField(
        hint_text="Input analytical query...", expand=True,
        border_color="#333333", focused_border_color=ft.Colors.TEAL_400,
        bgcolor="#0A0A0A", border_radius=4, on_submit=handle_submit, multiline=False,
        text_size=13
    )

    send_btn = ft.Container(
        content=ft.Icon(ft.Icons.ARROW_FORWARD_IOS, color=ft.Colors.BLACK, size=16),
        bgcolor=ft.Colors.TEAL_400, padding=12, border_radius=4, ink=True, on_click=handle_submit
    )
    
    main_chat = ft.Container(
        expand=True,
        content=ft.Column([
            chat_history,
            ft.Container(
                content=ft.Row([prompt_input, send_btn]), 
                padding=ft.padding.only(left=20, right=20, bottom=20, top=10), 
                bgcolor="#050505"
            )
        ])
    )

    page.add(ft.Row([sidebar, main_chat], expand=True, spacing=0))