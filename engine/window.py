# engine/window.py
import ctypes
from ctypes import wintypes
import os
from typing import Callable, Optional

# Win32 Constants
WS_EX_LAYERED = 0x00080000
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_TOPMOST = 0x00000008
WS_EX_TRANSPARENT = 0x00000020
WS_POPUP = 0x80000000

ULW_ALPHA = 0x00000002
AC_SRC_OVER = 0x00
AC_SRC_ALPHA = 0x01
BI_RGB = 0

WM_DESTROY = 0x0002
WM_LBUTTONDOWN = 0x0201
WM_LBUTTONUP = 0x0202
WM_MOUSEMOVE = 0x0200
WM_RBUTTONUP = 0x0205
WM_LBUTTONDBLCLK = 0x0203
WM_COMMAND = 0x0111
WM_USER = 0x0400
WM_TRAYICON = WM_USER + 20

SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOZORDER = 0x0004
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040

HWND_TOPMOST = -1
HWND_NOTOPMOST = -2

GWL_EXSTYLE = -20

TPM_LEFTALIGN = 0x0000
TPM_RIGHTBUTTON = 0x0002
TPM_RETURNCMD = 0x0100

NIM_ADD = 0x00000000
NIM_MODIFY = 0x00000001
NIM_DELETE = 0x00000002
NIF_MESSAGE = 0x00000001
NIF_ICON = 0x00000002
NIF_TIP = 0x00000004

MF_STRING = 0x00000000
MF_SEPARATOR = 0x00000800
MF_POPUP = 0x00000010

# 64-bit Type Aliases
LRESULT = ctypes.c_ssize_t
LONG_PTR = ctypes.c_ssize_t
HGDIOBJ = wintypes.HANDLE
HMENU = wintypes.HANDLE

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32
shell32 = ctypes.windll.shell32
kernel32 = ctypes.windll.kernel32

# Win32 Structures
class POINT(ctypes.Structure):
    _fields_ = [('x', wintypes.LONG), ('y', wintypes.LONG)]

class SIZE(ctypes.Structure):
    _fields_ = [('cx', wintypes.LONG), ('cy', wintypes.LONG)]

class BLENDFUNCTION(ctypes.Structure):
    _fields_ = [
        ('BlendOp', ctypes.c_byte),
        ('BlendFlags', ctypes.c_byte),
        ('SourceConstantAlpha', ctypes.c_byte),
        ('AlphaFormat', ctypes.c_byte)
    ]

class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ('biSize', wintypes.DWORD),
        ('biWidth', wintypes.LONG),
        ('biHeight', wintypes.LONG),
        ('biPlanes', wintypes.WORD),
        ('biBitCount', wintypes.WORD),
        ('biCompression', wintypes.DWORD),
        ('biSizeImage', wintypes.DWORD),
        ('biXPelsPerMeter', wintypes.LONG),
        ('biYPelsPerMeter', wintypes.LONG),
        ('biClrUsed', wintypes.DWORD),
        ('biClrImportant', wintypes.DWORD)
    ]

class BITMAPINFO(ctypes.Structure):
    _fields_ = [
        ('bmiHeader', BITMAPINFOHEADER)
    ]

class NOTIFYICONDATAW(ctypes.Structure):
    _fields_ = [
        ('cbSize', wintypes.DWORD),
        ('hWnd', wintypes.HWND),
        ('uID', wintypes.UINT),
        ('uFlags', wintypes.UINT),
        ('uCallbackMessage', wintypes.UINT),
        ('hIcon', wintypes.HICON),
        ('szTip', wintypes.WCHAR * 128),
        ('dwState', wintypes.DWORD),
        ('dwStateMask', wintypes.DWORD),
        ('szInfo', wintypes.WCHAR * 256),
        ('uTimeoutOrVersion', wintypes.UINT),
        ('szInfoTitle', wintypes.WCHAR * 64),
        ('dwInfoFlags', wintypes.DWORD),
    ]

# Function Signatures
WNDPROC = ctypes.WINFUNCTYPE(LRESULT, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)

class WNDCLASSEXW(ctypes.Structure):
    _fields_ = [
        ('cbSize', wintypes.UINT),
        ('style', wintypes.UINT),
        ('lpfnWndProc', WNDPROC),
        ('cbClsExtra', ctypes.c_int),
        ('cbWndExtra', ctypes.c_int),
        ('hInstance', wintypes.HINSTANCE),
        ('hIcon', wintypes.HICON),
        ('hCursor', wintypes.HICON),
        ('hbrBackground', wintypes.HBRUSH),
        ('lpszMenuName', wintypes.LPCWSTR),
        ('lpszClassName', wintypes.LPCWSTR),
        ('hIconSm', wintypes.HICON)
    ]

user32.DefWindowProcW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
user32.DefWindowProcW.restype = LRESULT

user32.GetDC.argtypes = [wintypes.HWND]
user32.GetDC.restype = wintypes.HDC

user32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
user32.ReleaseDC.restype = ctypes.c_int

gdi32.CreateCompatibleDC.argtypes = [wintypes.HDC]
gdi32.CreateCompatibleDC.restype = wintypes.HDC

gdi32.DeleteDC.argtypes = [wintypes.HDC]
gdi32.DeleteDC.restype = wintypes.BOOL

gdi32.SelectObject.argtypes = [wintypes.HDC, HGDIOBJ]
gdi32.SelectObject.restype = HGDIOBJ

gdi32.DeleteObject.argtypes = [HGDIOBJ]
gdi32.DeleteObject.restype = wintypes.BOOL

user32.UpdateLayeredWindow.argtypes = [
    wintypes.HWND,
    wintypes.HDC,
    ctypes.POINTER(POINT),
    ctypes.POINTER(SIZE),
    wintypes.HDC,
    ctypes.POINTER(POINT),
    wintypes.COLORREF,
    ctypes.POINTER(BLENDFUNCTION),
    wintypes.DWORD
]
user32.UpdateLayeredWindow.restype = wintypes.BOOL

gdi32.CreateDIBSection.argtypes = [
    wintypes.HDC,
    ctypes.POINTER(BITMAPINFO),
    wintypes.UINT,
    ctypes.POINTER(ctypes.c_void_p),
    wintypes.HANDLE,
    wintypes.DWORD
]
gdi32.CreateDIBSection.restype = wintypes.HBITMAP

user32.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.UINT]
user32.SetWindowPos.restype = wintypes.BOOL

user32.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
user32.ShowWindow.restype = wintypes.BOOL

user32.UpdateWindow.argtypes = [wintypes.HWND]
user32.UpdateWindow.restype = wintypes.BOOL

user32.SetCapture.argtypes = [wintypes.HWND]
user32.SetCapture.restype = wintypes.HWND

user32.ReleaseCapture.restype = wintypes.BOOL

user32.GetCursorPos.argtypes = [ctypes.POINTER(POINT)]
user32.GetCursorPos.restype = wintypes.BOOL

user32.SetForegroundWindow.argtypes = [wintypes.HWND]
user32.SetForegroundWindow.restype = wintypes.BOOL

user32.CreatePopupMenu.restype = HMENU

user32.DestroyMenu.argtypes = [HMENU]
user32.DestroyMenu.restype = wintypes.BOOL

user32.AppendMenuW.argtypes = [HMENU, wintypes.UINT, ctypes.c_size_t, wintypes.LPCWSTR]
user32.AppendMenuW.restype = wintypes.BOOL

user32.TrackPopupMenu.argtypes = [HMENU, wintypes.UINT, ctypes.c_int, ctypes.c_int, ctypes.c_int, wintypes.HWND, ctypes.c_void_p]
user32.TrackPopupMenu.restype = wintypes.BOOL

shell32.Shell_NotifyIconW.argtypes = [wintypes.DWORD, ctypes.POINTER(NOTIFYICONDATAW)]
shell32.Shell_NotifyIconW.restype = wintypes.BOOL

GetWindowLongPtrW = getattr(user32, 'GetWindowLongPtrW', user32.GetWindowLongW)
GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
GetWindowLongPtrW.restype = LONG_PTR

SetWindowLongPtrW = getattr(user32, 'SetWindowLongPtrW', user32.SetWindowLongW)
SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, LONG_PTR]
SetWindowLongPtrW.restype = LONG_PTR

class DesktopCompanionWindow:
    def __init__(self, title: str, on_click: Callable, on_menu_action: Callable, icon_path: str):
        self.title = title
        self.on_click = on_click
        self.on_menu_action = on_menu_action
        self.icon_path = icon_path

        self.hwnd = None
        self.hinstance = kernel32.GetModuleHandleW(None)
        self.hicon = None

        self.win_x = 100
        self.win_y = 100
        self.win_w = 380
        self.win_h = 490

        self.is_dragging = False
        self.drag_start_cursor = (0, 0)
        self.drag_start_win = (0, 0)
        self.is_topmost = True
        self.is_click_through = False
        self.running = True

        self._wndproc_ref = WNDPROC(self._wndproc)
        self._init_window()
        self._init_tray()

    def _init_window(self):
        class_name = "VenkateshwaraCompanionClass"

        if os.path.exists(self.icon_path):
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x00000010
            LR_DEFAULTSIZE = 0x00000040
            self.hicon = user32.LoadImageW(None, self.icon_path, IMAGE_ICON, 0, 0, LR_LOADFROMFILE | LR_DEFAULTSIZE)

        wndclass = WNDCLASSEXW()
        wndclass.cbSize = ctypes.sizeof(WNDCLASSEXW)
        wndclass.style = 0x0008 # CS_DBLCLKS
        wndclass.lpfnWndProc = self._wndproc_ref
        wndclass.hInstance = self.hinstance
        wndclass.hCursor = user32.LoadCursorW(None, 32512) # IDC_ARROW
        wndclass.hIcon = self.hicon
        wndclass.lpszClassName = class_name

        user32.RegisterClassExW(ctypes.byref(wndclass))

        screen_w = user32.GetSystemMetrics(0)
        screen_h = user32.GetSystemMetrics(1)
        self.win_x = screen_w - self.win_w - 40
        self.win_y = screen_h - self.win_h - 60

        ex_style = WS_EX_LAYERED | WS_EX_TOOLWINDOW
        if self.is_topmost:
            ex_style |= WS_EX_TOPMOST

        self.hwnd = user32.CreateWindowExW(
            ex_style,
            class_name,
            self.title,
            WS_POPUP,
            self.win_x,
            self.win_y,
            self.win_w,
            self.win_h,
            0, 0, self.hinstance, 0
        )

        user32.ShowWindow(self.hwnd, 5) # SW_SHOW
        user32.UpdateWindow(self.hwnd)

    def _init_tray(self):
        self.nid = NOTIFYICONDATAW()
        self.nid.cbSize = ctypes.sizeof(NOTIFYICONDATAW)
        self.nid.hWnd = self.hwnd
        self.nid.uID = 1
        self.nid.uFlags = NIF_MESSAGE | NIF_ICON | NIF_TIP
        self.nid.uCallbackMessage = WM_TRAYICON
        self.nid.hIcon = self.hicon
        self.nid.szTip = "Lord Venkateshwara Companion"
        shell32.Shell_NotifyIconW(NIM_ADD, ctypes.byref(self.nid))

    def _remove_tray(self):
        if hasattr(self, 'nid') and self.hwnd:
            shell32.Shell_NotifyIconW(NIM_DELETE, ctypes.byref(self.nid))

    def set_position(self, x: int, y: int):
        self.win_x = x
        self.win_y = y
        user32.SetWindowPos(self.hwnd, 0, x, y, 0, 0, SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE)

    def set_topmost(self, topmost: bool):
        self.is_topmost = topmost
        h_after = HWND_TOPMOST if topmost else HWND_NOTOPMOST
        user32.SetWindowPos(self.hwnd, h_after, 0, 0, 0, 0, SWP_NOMOVE | SWP_NOSIZE | SWP_NOACTIVATE)

    def set_click_through(self, click_through: bool):
        self.is_click_through = click_through
        ex_style = GetWindowLongPtrW(self.hwnd, GWL_EXSTYLE)
        if click_through:
            ex_style |= WS_EX_TRANSPARENT
        else:
            ex_style &= ~WS_EX_TRANSPARENT
        SetWindowLongPtrW(self.hwnd, GWL_EXSTYLE, ex_style)

    def update_frame(self, width: int, height: int, bgra_bytes: bytes):
        if not self.hwnd:
            return
        self.win_w = width
        self.win_h = height

        screen_dc = user32.GetDC(0)
        mem_dc = gdi32.CreateCompatibleDC(screen_dc)

        bmi = BITMAPINFO()
        bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
        bmi.bmiHeader.biWidth = width
        bmi.bmiHeader.biHeight = -height # Top-down
        bmi.bmiHeader.biPlanes = 1
        bmi.bmiHeader.biBitCount = 32
        bmi.bmiHeader.biCompression = BI_RGB

        bits_ptr = ctypes.c_void_p()
        hbitmap = gdi32.CreateDIBSection(
            mem_dc,
            ctypes.byref(bmi),
            0,
            ctypes.byref(bits_ptr),
            0,
            0
        )

        if bits_ptr.value and hbitmap:
            ctypes.memmove(bits_ptr, bgra_bytes, len(bgra_bytes))
            old_bmp = gdi32.SelectObject(mem_dc, hbitmap)

            pt_src = POINT(0, 0)
            pt_dst = POINT(self.win_x, self.win_y)
            sz = SIZE(width, height)

            blend = BLENDFUNCTION()
            blend.BlendOp = AC_SRC_OVER
            blend.BlendFlags = 0
            blend.SourceConstantAlpha = 255
            blend.AlphaFormat = AC_SRC_ALPHA

            user32.UpdateLayeredWindow(
                self.hwnd,
                screen_dc,
                ctypes.byref(pt_dst),
                ctypes.byref(sz),
                mem_dc,
                ctypes.byref(pt_src),
                0,
                ctypes.byref(blend),
                ULW_ALPHA
            )

            gdi32.SelectObject(mem_dc, old_bmp)

        if hbitmap:
            gdi32.DeleteObject(hbitmap)
        gdi32.DeleteDC(mem_dc)
        user32.ReleaseDC(0, screen_dc)

    def _show_context_menu(self):
        hmenu = user32.CreatePopupMenu()

        user32.AppendMenuW(hmenu, MF_STRING, 100, "🙏 Divine Blessing (Ashirwad)")
        user32.AppendMenuW(hmenu, MF_STRING, 101, "🌸 Offer Flowers (Pushparchana)")
        user32.AppendMenuW(hmenu, MF_STRING, 102, "🪔 Perform Aarti / Light Diya")
        user32.AppendMenuW(hmenu, MF_STRING, 103, "🟡 Offer Naivedyam (Tirupati Laddu)")
        user32.AppendMenuW(hmenu, MF_STRING, 104, "📜 Recite Daily Shloka / Blessing")
        user32.AppendMenuW(hmenu, MF_STRING, 105, "🔔 Ring Temple Bell")
        user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, "")
        user32.AppendMenuW(hmenu, MF_STRING, 106, "✨ Switch Form (Chibi ⇄ Majestic)")

        h_sub_scale = user32.CreatePopupMenu()
        user32.AppendMenuW(h_sub_scale, MF_STRING, 110, "Compact (75%)")
        user32.AppendMenuW(h_sub_scale, MF_STRING, 111, "Standard (100%)")
        user32.AppendMenuW(h_sub_scale, MF_STRING, 112, "Large (125%)")
        user32.AppendMenuW(h_sub_scale, MF_STRING, 113, "Grand (150%)")
        user32.AppendMenuW(hmenu, MF_POPUP, ctypes.c_size_t(h_sub_scale), "🔍 Companion Size")

        user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, "")
        user32.AppendMenuW(hmenu, MF_STRING, 107, "🔊 Toggle Sound")
        user32.AppendMenuW(hmenu, MF_STRING, 108, "📌 Always on Top")
        user32.AppendMenuW(hmenu, MF_STRING, 109, "👻 Click-Through Mode")
        user32.AppendMenuW(hmenu, MF_SEPARATOR, 0, "")
        user32.AppendMenuW(hmenu, MF_STRING, 199, "🚪 Close Companion")

        pt = POINT()
        user32.GetCursorPos(ctypes.byref(pt))

        user32.SetForegroundWindow(self.hwnd)
        cmd = user32.TrackPopupMenu(
            hmenu,
            TPM_RIGHTBUTTON | TPM_RETURNCMD,
            pt.x,
            pt.y,
            0,
            self.hwnd,
            0
        )
        user32.DestroyMenu(hmenu)

        if cmd > 0:
            self.on_menu_action(cmd)

    def _wndproc(self, hwnd, msg, wparam, lparam):
        if msg == WM_LBUTTONDOWN:
            self.is_dragging = True
            user32.SetCapture(hwnd)
            pt = POINT()
            user32.GetCursorPos(ctypes.byref(pt))
            self.drag_start_cursor = (pt.x, pt.y)
            self.drag_start_win = (self.win_x, self.win_y)
            return 0

        elif msg == WM_MOUSEMOVE:
            if self.is_dragging:
                pt = POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                dx = pt.x - self.drag_start_cursor[0]
                dy = pt.y - self.drag_start_cursor[1]
                self.win_x = self.drag_start_win[0] + dx
                self.win_y = self.drag_start_win[1] + dy
                user32.SetWindowPos(
                    self.hwnd, 0, self.win_x, self.win_y, 0, 0,
                    SWP_NOSIZE | SWP_NOZORDER | SWP_NOACTIVATE
                )
            return 0

        elif msg == WM_LBUTTONUP:
            if self.is_dragging:
                self.is_dragging = False
                user32.ReleaseCapture()
                pt = POINT()
                user32.GetCursorPos(ctypes.byref(pt))
                dx = abs(pt.x - self.drag_start_cursor[0])
                dy = abs(pt.y - self.drag_start_cursor[1])
                if dx < 6 and dy < 6:
                    self.on_click()
            return 0

        elif msg == WM_LBUTTONDBLCLK:
            self.on_menu_action(102)
            return 0

        elif msg == WM_RBUTTONUP:
            self._show_context_menu()
            return 0

        elif msg == WM_TRAYICON:
            if lparam in (WM_RBUTTONUP, WM_LBUTTONUP):
                self._show_context_menu()
            return 0

        elif msg == WM_DESTROY:
            self._remove_tray()
            self.running = False
            user32.PostQuitMessage(0)
            return 0

        return user32.DefWindowProcW(hwnd, msg, wparam, lparam)

    def pump_messages(self):
        msg = wintypes.MSG()
        while user32.PeekMessageW(ctypes.byref(msg), 0, 0, 0, 1): # PM_REMOVE
            user32.TranslateMessage(ctypes.byref(msg))
            user32.DispatchMessageW(ctypes.byref(msg))
