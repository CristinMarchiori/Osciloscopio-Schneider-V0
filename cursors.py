# cursors.py
# Cursores verticais A/B + medições (Tektronix style)

CURSOR_A_COLOR = "#00FFFF"
CURSOR_B_COLOR = "#FFFF00"


class CursorState:
    def __init__(self):
        self.cursorA_enabled = False
        self.cursorB_enabled = False
        self.cursorA_x = None
        self.cursorB_x = None
        self.cursorA_line = None
        self.cursorB_line = None
        self.cursor_selected = None
        self.cursor_dragging = False


# ==========================================================
# UTILS
# ==========================================================
def format_time(value):
    abs_v = abs(value)
    sign = "-" if value < 0 else ""
    if abs_v >= 1:
        return f"{sign}{abs_v:.3f} s"
    elif abs_v >= 1e-3:
        return f"{sign}{abs_v*1e3:.3f} ms"
    elif abs_v >= 1e-6:
        return f"{sign}{abs_v*1e6:.3f} µs"
    else:
        return f"{sign}{abs_v*1e9:.3f} ns"


# ==========================================================
# RESET VISUAL
# ==========================================================
def reset_cursors_visual(state: CursorState):
    if state.cursorA_line is not None:
        try: state.cursorA_line.remove()
        except: pass
    if state.cursorB_line is not None:
        try: state.cursorB_line.remove()
        except: pass

    state.cursorA_line = None
    state.cursorB_line = None
    state.cursorA_x = None
    state.cursorB_x = None


# ==========================================================
# MEDIÇÕES
# ==========================================================
def atualizar_medidas(state: CursorState, cursor_var_a, cursor_var_b, medidas_text):
    if not (cursor_var_a.get() and cursor_var_b.get()):
        medidas_text.set_text("")
        return

    if state.cursorA_x is None or state.cursorB_x is None:
        medidas_text.set_text("")
        return

    XA = state.cursorA_x
    XB = state.cursorB_x

    dT = XB - XA
    abs_dt = abs(dT)
    freq = (1.0 / abs_dt) if abs_dt > 0 else 0.0

    medidas_text.set_text(
        f"XA: {format_time(XA)}\n"
        f"XB: {format_time(XB)}\n"
        f"Δt: {format_time(dT)}\n"
        f"Freq: {freq:,.3f} Hz" if freq > 0 else "∞"
    )


# ==========================================================
# TOGGLE DOS CURSORES (🔥 CHAVE DA CORREÇÃO 🔥)
# ==========================================================
def toggle_cursor(which, state: CursorState, ax, canvas,
                  running, cursor_var_a, cursor_var_b, medidas_text):

    if running:
        cursor_var_a.set(False)
        cursor_var_b.set(False)
        return

    if which == "A":
        state.cursorA_enabled = cursor_var_a.get()
        if state.cursorA_enabled:
            xmin, xmax = ax.get_xlim()
            state.cursorA_x = xmin + 0.25 * (xmax - xmin)
            state.cursorA_line = ax.axvline(
                state.cursorA_x,
                color=CURSOR_A_COLOR,
                linewidth=1.8,
                zorder=10
            )
        else:
            if state.cursorA_line:
                state.cursorA_line.remove()
            state.cursorA_line = None
            state.cursorA_x = None

    elif which == "B":
        state.cursorB_enabled = cursor_var_b.get()
        if state.cursorB_enabled:
            xmin, xmax = ax.get_xlim()
            state.cursorB_x = xmin + 0.75 * (xmax - xmin)
            state.cursorB_line = ax.axvline(
                state.cursorB_x,
                color=CURSOR_B_COLOR,
                linewidth=1.8,
                zorder=10
            )
        else:
            if state.cursorB_line:
                state.cursorB_line.remove()
            state.cursorB_line = None
            state.cursorB_x = None

    # 🔑 ATUALIZA MEDIÇÕES IMEDIATAMENTE
    atualizar_medidas(state, cursor_var_a, cursor_var_b, medidas_text)

    canvas.draw_idle()
