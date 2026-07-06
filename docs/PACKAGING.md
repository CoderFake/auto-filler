# Đóng gói Auto-Filler (Windows & macOS)

Hướng dẫn build app thành file chạy độc lập (không cần cài Python) cho người
dùng cuối, dùng **`uv`** + **PyInstaller**.

![Build pipeline](images/build-pipeline.png)

> **Lưu ý quan trọng nhất:** App này dùng **QML** cho giao diện. QML *không phải*
> file Python nên PyInstaller **không tự động** đóng gói nó. Bắt buộc phải build
> qua file [`autofill.spec`](../autofill.spec) đã cấu hình sẵn — chạy
> `pyinstaller src/autofill/main.py` trực tiếp sẽ ra app mở lên trắng bóc / tự tắt.

---

## 0. Chuẩn bị (cả 2 OS)

Cài [uv](https://docs.astral.sh/uv/) nếu chưa có, rồi trong thư mục dự án:

```bash
# cài toàn bộ dependency (PyQt6, selenium) vào .venv
uv sync

# thêm PyInstaller vào nhóm dev
uv add --dev pyinstaller
```

Kiểm tra app chạy được từ source trước khi đóng gói:

```bash
uv run autofill
```

> ⚠️ **Build trên OS nào thì ra file cho OS đó.** PyInstaller **không** cross-compile
> — muốn có `.exe` thì phải build trên Windows, muốn có `.app` thì build trên macOS.

---

## 1. Windows → `AutoFiller.exe`

Mở **PowerShell** trong thư mục dự án:

```powershell
uv run pyinstaller autofill.spec
```

Kết quả nằm ở:

```
dist\
└─ AutoFiller\
   ├─ AutoFiller.exe        ← chạy cái này
   ├─ _internal\            ← Python runtime, Qt, QML... (đừng xoá)
   └─ ...
```

- Gửi cho người dùng: **nén cả thư mục `dist\AutoFiller\`** thành `.zip`.
  Không gửi mình mỗi file `.exe` — nó cần thư mục `_internal` đi kèm.
- Chạy: giải nén rồi double-click `AutoFiller.exe`.

### Windows: các lỗi thường gặp

| Triệu chứng | Nguyên nhân | Cách xử lý |
|---|---|---|
| Mở lên trắng rồi tắt | Thiếu QML | Đảm bảo build bằng `autofill.spec`, không phải `main.py` trực tiếp |
| `module "QtQuick.Controls" is not installed` | Thiếu Qt QML plugin | `autofill.spec` đã `collect_all("PyQt6")` — build lại đúng spec |
| SmartScreen chặn "Unknown publisher" | Chưa ký số (code signing) | Bấm *More info → Run anyway*, hoặc mua chứng chỉ ký để phát hành chính thức |
| Antivirus cảnh báo | Đặc thù của exe do PyInstaller đóng gói | Bình thường; ký số + nộp mẫu cho hãng AV nếu phát hành rộng |

---

## 2. macOS → `AutoFiller.app`

Trong **Terminal**:

```bash
uv run pyinstaller autofill.spec
```

Kết quả:

```
dist/
└─ AutoFiller.app        ← kéo vào /Applications hoặc chạy trực tiếp
```

Chạy thử:

```bash
open dist/AutoFiller.app
```

### macOS: qua cửa Gatekeeper

App chưa được Apple notarize sẽ bị chặn lần đầu ("*cannot be opened because the
developer cannot be verified*"). Cách mở:

- **Cách 1 (người dùng):** Chuột phải vào app → **Open** → **Open** lại lần nữa.
- **Cách 2 (gỡ cờ quarantine bằng lệnh):**

  ```bash
  xattr -dr com.apple.quarantine dist/AutoFiller.app
  ```

- **Phát hành chính thức:** cần Apple Developer ID + `codesign` + `notarytool`
  (nằm ngoài phạm vi tài liệu này).

Gửi cho người dùng: nén `AutoFiller.app` thành `.zip` (Finder → *Compress*), hoặc
đóng thành `.dmg`.

---

## 3. Về ChromeDriver (cả 2 OS)

App dùng **Selenium Manager** (có sẵn trong Selenium 4) để **tự tải chromedriver**
khớp phiên bản Chrome — nên **không cần** bundle driver vào app.

- ✅ Máy đích **phải có Google Chrome** đã cài.
- ✅ **Lần chạy đầu cần Internet** để Selenium tải driver về (cache lại các lần sau).
- ❓ Nếu cần chạy **hoàn toàn offline**: tải sẵn `chromedriver` đúng phiên bản, thêm
  vào `datas` trong `autofill.spec`, và chỉnh code khởi tạo driver để trỏ tới đường
  dẫn đó. (Hiện chưa làm — hỏi nếu bạn cần.)

---

## 4. Tóm tắt lệnh

```bash
# một lần
uv sync
uv add --dev pyinstaller

# mỗi lần build (chạy trên đúng OS muốn xuất)
uv run pyinstaller autofill.spec

# kết quả
#   Windows: dist/AutoFiller/AutoFiller.exe   (zip cả thư mục AutoFiller/)
#   macOS:   dist/AutoFiller.app
```

> Mẹo: xoá `build/` và `dist/` giữa các lần build nếu gặp lỗi lạ:
> `rm -rf build dist` (macOS) / `Remove-Item -Recurse -Force build, dist` (Windows).
