
Ran list current project files

Dựa trên việc rà soát toàn bộ mã nguồn hiện tại (`web-russian-lang/`, `Agents/`, `utils/`, `docs/`, `scripts/`), dưới đây là phân tích hiện trạng và các đề xuất nâng cấp thiết thực nhất cho dự án:

---

### 1. Đánh giá nhanh hiện trạng dự án

* **Điểm mạnh:**
  * Kiến trúc gọn, chạy được cả cục bộ (`127.0.0.1:8080`) lẫn cloud (`serve.py` đọc `$PORT`), giao diện Flat UI sạch sẽ.
  * Đã có **32 bài học A1–C1** + bảng 33 chữ cái tương tác (`js/data.js`), hệ thống Quiz + xuất CSV UTF-8 BOM (`js/app.js`), **2 AI Agents** (`agent_supporter.py`, `agent_writing_practice.py`), **Vector DB 3.684 chunks / 54 tài liệu** (`Agents/vector_db.py`), upload tài liệu (`utils/save/docs_save.py`) và chẩn đoán cơ bản (`utils/troubleshoot/trouble_shoot.py`).
* **Điểm nghẽn / khoảng trống hiện tại:**
  * **Chưa có mục Settings:** Mọi cấu hình (API key, model, tốc độ đọc Web Speech, trình độ mục tiêu, chế độ hiển thị) đang bị hardcode trong code (`agent_supporter.py`, `app.js`).
  * **Troubleshoot mới kiểm tra bề mặt:** `trouble_shoot.py` chưa kiểm tra quyền ghi đĩa, kích thước file `russian_vectordb.pkl` (~46 MB), các thư viện Python bắt buộc (`pypdf`, `docx`, `sklearn`), chưa có nút xem log `utils/logs/troubleshoot_history.jsonl` hay nút **Rebuild Vector DB** trên Web.
  * **Chưa khai thác hết kho `Ngôn ngữ Nga 🇷🇺/`:** Trong kho có tới **90 file `.mp3` bản xứ** (`TB 00–75.mp3`, `WB 00–13.mp3`) và **14 đề thi TRKI** nhưng Web hiện mới dùng `speechSynthesis` của trình duyệt.

---

### 2. Phần Settings (Cài đặt) nên bổ sung những gì?

Nên thêm một tab hoặc modal **⚙️ Cài đặt (Settings)** chia thành 2 nhóm rõ ràng:

#### A. Cài đặt cho Người học (lưu `localStorage`)

1. **Giọng đọc & Phát âm (Web Speech API):**
   * Thanh trượt chỉnh tốc độ đọc (`0.6x` – `1.2x`, hiện đang cố định `0.85` / `0.88` trong `app.js`).
   * Chọn giọng đọc tiếng Nga (`ru-RU`) nếu trình duyệt có nhiều voice, kèm nút **Nghe thử**.
2. **Hiển thị học tập:**
   * Bật/tắt **Hiển thị dấu trọng âm (Ударение)** và **Phiên âm IPA** trên Flashcards/bài học (để tự kiểm tra khả năng đọc không cần trợ giúp).
   * Chọn **Trình độ mặc định** (`A1`, `A2`, `B1`, `B2-C1`) để tự lọc sẵn Quiz, Flashcard và câu luyện dịch khi vừa mở web.
   * Bật/tắt **Dark Mode** (Flat Dark) cho người học ban đêm.
3. **Sao lưu & Khôi phục dữ liệu cá nhân:**
   * Nút **Export / Import JSON** toàn bộ `russian_learning_history` + lịch sử luyện dịch (tránh mất dữ liệu khi xóa cache trình duyệt).

#### B. Cài đặt Hệ thống & AI Agent (lưu file `.env` hoặc `config/settings.json`)

1. **Cấu hình LLM & Bảo mật API Key:**
   * Hiện tại `Agents/agent_supporter.py` đang để fallback key trực tiếp trong code (`_get_nvidia_api_key`). Nên cho phép nhập/cập nhật `NVIDIA_API_KEY` (hoặc OpenAI-compatible key) ngay trong Settings (ẩn dạng `nvapi-****`) và lưu vào `.env` (nhớ thêm `.env` vào `.gitignore`).
   * Cho phép chọn **Model** hoặc chỉnh `temperature` / `max_tokens`, và nút bật/tắt **Chế độ Offline (chỉ dùng Vector DB + từ điển cục bộ, không gọi LLM)**.
2. **Cấu hình Vector DB & Upload:**
   * Hiển thị đường dẫn lưu upload (`DEFAULT_UPLOAD_DIR`), chỉnh giới hạn `MAX_BYTES` (hiện 20 MB) và `max_pages_per_pdf` (hiện 35 trang).

---

### 3. Phần Troubleshooting nên bổ sung những gì?

Mở rộng cả [utils/troubleshoot/trouble_shoot.py](file:///e:/Tiếng Nga/Ngôn ngữ Nga 🇷🇺-20261019T155749Z-1-001/utils/troubleshoot/trouble_shoot.py) lẫn tab **🛠️ Tài liệu & Hệ thống** trên Web:

1. **Kiểm tra sức khỏe môi trường & Dependencies:**
   * Check từng thư viện quan trọng (`pypdf`, `python-docx`, `scikit-learn`, `numpy`, `openai`, `langchain_nvidia_ai_endpoints`) và báo rõ thiếu gói nào + lệnh `pip install` tương ứng.
   * Kiểm tra quyền ghi vào `Agents/vector_store/`, `Ngôn ngữ Nga 🇷🇺/Tai_lieu_hoc_thuat/` và `utils/logs/`.
2. **Kiểm tra chi tiết Vector DB:**
   * Báo dung lượng file `russian_vectordb.pkl` (~46 MB), số chunks theo từng nguồn (`docs/` vs `Ngôn ngữ Nga 🇷🇺/`), liệt kê các PDF lỗi/scan không trích xuất được text (như các dòng `invalid pdf header` đã thấy khi chạy `vector_db.py`) để người dùng biết cuốn nào cần OCR.
   * Thêm nút **🔄 Rebuild Vector DB** và **🧪 Test Truy vấn RAG** (nhập 1 câu bất kỳ để xem top 3 chunks Vector DB trả về + điểm `score`, giúp debug xem Bot có tìm đúng tài liệu không).
3. **Nâng cấp `check_agent_quouta()` & Xem Log:**
   * Thêm đo độ trễ của riêng từng Agent (`agent_supporter` và `agent_writing_practice`), kiểm tra kết nối DNS/SSL tới `integrate.api.nvidia.com`.
   * Thêm khung **📜 Xem Log Troubleshoot** trên Web đọc trực tiếp 20 dòng gần nhất từ `utils/logs/troubleshoot_history.jsonl`, kèm nút **Xóa log** hoặc **Tải log**.
4. **Hành động sửa nhanh (Quick Fix / Self-Heal):**
   * Nếu phát hiện `russian_vectordb.pkl` bị hỏng hoặc chưa tồn tại -> hiện nút **Khởi tạo lại ngay**.
   * Kiểm tra xem trình duyệt có hỗ trợ `speechSynthesis` với voice `ru-RU` không (nhiều máy Windows chưa cài gói ngôn ngữ Russian TTS sẽ bị im lặng khi bấm nút Phát âm).

---

### 4. Nên bổ sung những tính năng nào cho dự án?

Ưu tiên theo mức độ giá trị thực tế cho người học tiếng Nga và tận dụng đúng tài nguyên đang có sẵn:

1. **Nghe Audio bản xứ từ kho `Ngôn ngữ Nga 🇷🇺/` (Ưu tiên cao):**
   * Tích hợp trình phát Audio (`<audio>`) kết nối trực tiếp 90 file `.mp3` trong `A1 Ngôn ngữ Nga/Vào Bài (NEW)/Учебник/` (`TB 00–75.mp3`) và `Рабочая тетрадь/` (`WB 00–13.mp3`) vào bài học A1 và chế độ **Luyện Nghe – Chép chính tả (Dictation)**.
2. **Phòng Thi Thử TRKI có bấm giờ (Mock Exam Timer):**
   * Mô phỏng bài thi TRKI thật (A1, A2, B1, B2) với đồng hồ đếm ngược 50 phút, đủ các phần *Từ vựng – Ngữ pháp*, *Đọc hiểu*, đánh giá ngưỡng đạt **66%** theo đúng tài liệu `docs/06_luyen_thi_TRKI_va_ngan_hang_de.md`, và xuất phiếu điểm CSV.
3. **Ôn tập Từ vựng ngắt quãng (Spaced Repetition / SRS) & Đánh dấu từ khó:**
   * Nâng cấp tab Flashcards để người dùng bấm **Đã thuộc / Cần ôn lại**, tự động lên lịch nhắc từ hay quên (lưu `localStorage`) và mở rộng kho từ vựng từ 15 từ hiện tại lên theo từng bài học A1–C1.
4. **Công cụ Tra cứu Biến cách & Chia động từ tương tác (Inflection Lab):**
   * Cho phép nhập 1 danh từ/động từ tiếng Nga bất kỳ (hoặc chọn từ danh sách mẫu), AI Agent hoặc bảng quy tắc tự động sinh đủ **6 cách (số ít & số nhiều)** hoặc **chia 6 ngôi hiện tại + quá khứ + cặp thể НСВ/СВ**.
5. **Lưu lịch sử luyện dịch vào `localStorage` + Quản lý/Xóa tài liệu đã Upload:**
   * Hiện tại `WritingState.history` trong `app.js` chỉ lưu trên RAM (F5 là mất, khác với `AppState.history` của Quiz đã lưu `localStorage`). Nên đồng bộ `WritingState.history` vào `localStorage`, và bổ sung nút **Xóa tài liệu** trong `docs_save.py` + `vector_db.py` (kèm xóa chunks tương ứng).
6. **Bảo mật & Triển khai (Deploy):**
   * Chuyển `NVIDIA_API_KEY` ra biến môi trường/`.env` thay vì để hardcode trong `agent_supporter.py` trước khi push lên GitHub công khai (`Mercenarya`), vì GitHub Secret Scanning có thể cảnh báo hoặc thu hồi key nếu phát hiện key thật trong commit.

Nếu bạn muốn, tôi có thể bắt tay triển khai ngay **Tab Settings + Nâng cấp Troubleshoot (xem log, test RAG, kiểm tra thư viện/TTS)** hoặc **Trình phát Audio bản xứ + lưu `WritingState` vào `localStorage`** trước. Bạn muốn ưu tiên làm phần nào?
