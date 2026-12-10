import customtkinter as ctk

from src.gui import ValidadorApp


def main():
    """Inicializa a aplicação desktop."""

    ctk.set_appearance_mode("light")

    ctk.set_default_color_theme("green")

    app = ValidadorApp()

    app.mainloop()


if __name__ == "__main__":
    main()