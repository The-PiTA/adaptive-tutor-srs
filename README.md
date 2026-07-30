# Trợ giảng AI thích ứng (SRS + Socratic)

> Bài toán 2/4 — nguồn: `Tổng hợp Repo AI Thực chiến.xlsx`, sheet `Repo Tổng Hợp`, dòng 6

Chatbot dạy theo phương pháp Socratic, điều chỉnh độ khó dựa trên hành vi trả lời,
kết hợp spaced repetition (FSRS/BKT) để nhắc lại.

| | |
|---|---|
| **Input** | Câu hỏi học sinh, lịch sử trả lời, mục tiêu học |
| **Output** | Câu hỏi dẫn dắt + lịch ôn tập cá nhân hoá |

## Repo tham khảo

| Vai trò | Repo | Tech stack | Trạng thái |
|---|---|---|---|
| Chính | [`zijinz456/OpenTutor`](https://github.com/zijinz456/OpenTutor) | FastAPI, Next.js, FSRS, Bayesian Knowledge Tracing | ✅ chạy full stack |
| Liên quan | [`undertheseanlp/underthesea`](https://github.com/undertheseanlp/underthesea) | Python, Apache-2.0, tách từ / POS / NER | ✅ chạy được |

Fork đã customize: [hoanglong7802/OpenTutor @ `vietnamese-adaptation`](https://github.com/hoanglong7802/OpenTutor/tree/vietnamese-adaptation)

## Quan hệ với bài toán 1

**Dùng cùng một repo chính với [`quiz-flashcard-generator`](https://github.com/The-PiTA/quiz-flashcard-generator)**
(OpenTutor xuất hiện ở cả dòng 3 và dòng 6 trong file Excel), nhưng khai thác nhóm tính năng
khác: FSRS spaced repetition + Bayesian Knowledge Tracing + Socratic engine, thay vì đường
sinh quiz/flashcard.

Bốn bản sửa nền tảng (encoding UTF-8, chỉ thị ngôn ngữ, timeout cấu hình được, `.env` theo CWD)
áp dụng cho cả hai bài toán — chi tiết ở README của bài toán 1. Cách cài đặt cũng giống, xem
`scripts/setup.ps1`.

## Tính năng liên quan trong OpenTutor

Repo có sẵn các module đúng hướng bài toán, nhưng **mặc định tắt hết** sau cờ thử nghiệm:

```ini
ENABLE_EXPERIMENTAL_LOOM=true     # Knowledge graph: concept mastery, prerequisites, learning path
ENABLE_EXPERIMENTAL_LECTOR=true   # Semantic spaced review, interference-aware
ENABLE_EXPERIMENTAL_CAT=true      # CAT adaptive pretest — ước lượng năng lực khi cold-start
```

Đã xác nhận qua `GET /api/features` là cả ba đều `false` khi chưa bật:

```json
{"loom": false, "lector": false, "cat_pretest": false, "browser": false, "vision": false}
```

Các endpoint tương ứng đã tồn tại trong 128 route của API:

| Nhóm | Endpoint |
|---|---|
| Quiz thích ứng | `POST /api/quiz/pretest/start`, `POST /api/quiz/pretest/answer` |
| Theo dõi mastery | `GET /api/quiz/{course_id}/mastery-history` |
| Phiên ôn tập | `GET /api/progress/courses/{id}/review-session`, `POST .../rate` |
| SRS flashcard | `GET /api/flashcards/due/{course_id}`, `POST /api/flashcards/review` |
| Chống nhiễu | `GET /api/flashcards/confusion-pairs/{course_id}`, `GET /api/flashcards/lector-order/{course_id}` |
| Xem lại câu sai | `GET /api/workflows/wrong-answer-review` |

Metadata FSRS đã được gắn vào mỗi flashcard sinh ra — xác nhận trong response thật:

```json
"fsrs": {"difficulty": 5.0, "stability": 0.0, "reps": 0, "lapses": 0, "state": "new", "due": null}
```

## Trạng thái xác minh — đọc kỹ phần này

| Hạng mục | Trạng thái |
|---|---|
| Stack chạy được (API + UI) | ✅ đã verify |
| Sinh flashcard kèm metadata FSRS | ✅ đã verify |
| Endpoint SRS/adaptive tồn tại | ✅ đã verify qua OpenAPI |
| **Vòng lặp Socratic + thích ứng độ khó thật** | ⚠️ **chưa test** |
| **Thuật toán FSRS/BKT có chạy đúng** | ⚠️ **chưa test** |

Ba cờ thử nghiệm chưa được bật và chạy thử. Nghĩa là phần *cốt lõi* của bài toán này —
điều chỉnh độ khó theo hành vi, lên lịch ôn tập cá nhân hoá — vẫn chưa có bằng chứng
hoạt động, chỉ có bằng chứng là code tồn tại.

Đây là việc cần làm tiếp trước khi chọn bài toán này để dự thi. Lý do đáng lưu ý: cờ được
tác giả để mặc định tắt và đặt tên `EXPERIMENTAL_`, nên khả năng chưa hoàn thiện là có thật.

## Vai trò của underthesea

Tiền xử lý tiếng Việt (tách từ / POS / NER) trước khi đưa vào pipeline dạy học.
Đã chạy thử OK nhưng **model general có sai sót đáng kể** — xem
[`vietnamese-nlp-analysis`](https://github.com/The-PiTA/vietnamese-nlp-analysis) để biết số đo.

## Cài đặt

```powershell
.\scripts\setup.ps1
```

Sau khi cài, bật ba cờ thử nghiệm trong `workspace\OpenTutor\.env` rồi restart backend.

## Các bài toán khác

- [`quiz-flashcard-generator`](https://github.com/The-PiTA/quiz-flashcard-generator) — dòng 3, cùng dùng OpenTutor
- [`vietnamese-nlp-analysis`](https://github.com/The-PiTA/vietnamese-nlp-analysis) — dòng 18
- [`vietnamese-legal-qa`](https://github.com/The-PiTA/vietnamese-legal-qa) — dòng 21
