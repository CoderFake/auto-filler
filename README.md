# Auto-Filler

Tool desktop tự động điền form đăng ký affiliate của **UpPromote** từ thông tin
influencer (tên + link mạng xã hội). Paste thông tin + danh sách URL, app phân
tích rồi mở Chrome, điền sẵn từng form — bạn chỉ việc review và bấm Submit.

- **GUI:** PyQt6 + QML (Material style, tự sáng/tối theo OS)
- **Automation:** Selenium (1 cửa sổ Chrome, mỗi URL 1 tab)
- **Kiến trúc:** MVC, field-mapping khai báo (thêm field mới rất dễ)

---

## Yêu cầu

- [uv](https://docs.astral.sh/uv/) (quản lý Python + dependency)
- Google Chrome đã cài trên máy
- Internet (lần chạy đầu, để Selenium tự tải chromedriver)

## Chạy từ source (dev)

```bash
uv sync          # cài dependency vào .venv
uv run autofill  # mở app
```

Cách dùng: nhập **Email / Password** (dùng chung cho mọi form), paste khối
**User info** (tên + link social) và **Registration URLs** (mỗi URL 1 dòng), bấm
**Run**. App mở Chrome, điền sẵn từng tab. Bạn tự bấm Submit trên trình duyệt.

> Field bị disable trên form của store nào đó (vd Twitter) sẽ được tự bỏ qua và
> ghi log, không gây lỗi.

---

## Build app (đóng gói)

![Build pipeline](docs/images/build-pipeline.png)

App dùng **QML** cho giao diện — QML không phải Python nên **bắt buộc build qua
file [`autofill.spec`](autofill.spec)** đã cấu hình sẵn (bundle QML + Qt runtime +
icon). Build thẳng `main.py` sẽ ra app trắng/tự tắt.

```bash
# một lần
uv add --dev pyinstaller

# build (chạy trên đúng OS muốn xuất — PyInstaller không cross-compile)
uv run pyinstaller autofill.spec
```

Kết quả:

| OS | Output | Gửi cho người dùng |
|---|---|---|
| **Windows** | `dist/AutoFiller/AutoFiller.exe` | zip cả thư mục `dist/AutoFiller/` |
| **macOS** | `dist/AutoFiller.app` | zip `AutoFiller.app` |

👉 **Chi tiết đầy đủ** (lỗi thường gặp, Gatekeeper macOS, SmartScreen Windows,
chromedriver offline): xem [`docs/PACKAGING.md`](docs/PACKAGING.md).

---

## Cấu trúc dự án

```
src/autofill/
├─ main.py                    # entry point, ghép MVC + nạp QML
├─ models/                    # Person, parser, settings (thuần Python, dễ test)
├─ views/
│  ├─ bridge.py               # cầu nối QObject ↔ QML
│  └─ qml/                    # Main.qml, ScrollableTextArea.qml
├─ controllers/app_controller.py
└─ automation/                # field_map, form_filler, browser_worker (Selenium)
src/static/img/               # logo + app.ico / app.icns
tests/                        # pytest (32 tests)
docs/                         # PACKAGING.md, specs, plans
autofill.spec                 # cấu hình PyInstaller
```

## Test

```bash
uv run pytest
```

## Thêm nền tảng social mới (vd LinkedIn)

Field-mapping là khai báo, thêm 1 dòng vào mỗi chỗ, không cần sửa logic:

1. `models/person.py` — thêm field: `linkedin: str = ""`
2. `models/parser.py` — thêm `DomainRule("linkedin.com", "linkedin", ...)`
3. `automation/field_map.py` — thêm `FieldSpec("linkedin", "<form_name>")`
