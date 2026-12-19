"""Danh sách thay đổi KBKTCN theo chính sách mật khẩu mới (BE commit f580add, FE 208e4d0) và API thời điểm
đổi mật khẩu gần nhất (GET /api/v1/auth/password-last-changed/).

Chạy: python kbktcn_password_policy.py  -> sinh kbktcn_password_policy.json
Rồi:  powershell -File apply_kbktcn_changes.ps1  -> áp vào KBKTCN_ATS_WEB_v1.0.xlsx qua Excel (giữ định dạng,
      tính lại cột Mã TC: utils/kbktcn.py đọc giá trị đã tính của công thức, openpyxl không tính được).
"""
import json
from pathlib import Path

HINT = ("Tối thiểu 8 ký tự, gồm chữ in hoa, chữ số và ký tự đặc biệt; không chứa tên tài khoản "
        "(phần trước @ của email).")
NEW_HINT = f"{HINT} Không trùng mật khẩu đã dùng trong 30 ngày gần đây."
MIN = "Mật khẩu phải có ít nhất 8 ký tự."
NO_UPPER = "Mật khẩu phải chứa ít nhất một chữ in hoa."
NO_DIGIT = "Mật khẩu phải chứa ít nhất một chữ số."
NO_SPECIAL = "Mật khẩu phải chứa ít nhất một ký tự đặc biệt."
NO_UPPER_SPECIAL = "Mật khẩu phải chứa ít nhất một chữ in hoa và một ký tự đặc biệt."
TOO_SIMPLE = "Mật khẩu phải chứa ít nhất một chữ in hoa, một chữ số và một ký tự đặc biệt."
USERNAME = "Mật khẩu không được giống hoặc chứa tên tài khoản (phần trước @ của email)."
REUSED = "Mật khẩu này đã được dùng trong 30 ngày gần đây. Vui lòng chọn mật khẩu khác."
SAME = "Mật khẩu mới phải khác mật khẩu hiện tại."
BLANK = "Trường này không được bỏ trống."
API = "GET /api/v1/auth/password-last-changed/"
HTML_PW = "<b>Bold1</b><img src=x onerror=...>"

LOGIN, PROFILE, RECRUITER = "Đăng nhập, Đăng ký", "Hồ sơ cá nhân", "Nhà tuyển dụng"

SPACES_REGISTER = (f'Sau khi nhấn Đăng ký:\n- Nhập < 8 ký tự space: thông báo "{MIN}"\n'
                   f'- Nhập ≥ 8 ký tự space (Xác nhận mật khẩu giống): thông báo "{TOO_SIMPLE}"\n'
                   "Đăng ký không thành công")
# Engine test chung lấy mọi câu trong ngoặc kép làm thông báo mong đợi -> chỉ để 1 câu trong ngoặc kép
SPACES_PROFILE = (f'2. Nhập < 8 ký tự space: thông báo "{MIN}" (nhập ≥ 8 ký tự space: báo thiếu chữ in hoa, '
                  "chữ số và ký tự đặc biệt). Không gửi yêu cầu đổi mật khẩu")

# (sheet, mã TC, {cột: nội dung mới}). Cột C = Các bước thực hiện, D = Kết quả mong muốn
EDITS = []
for tc in ("Login_103", "Login_211"):
    EDITS.append((LOGIN, tc, {"D": SPACES_REGISTER}))
for tc in ("Login_113", "Login_221"):
    EDITS.append((LOGIN, tc, {"C": "1. Nhập dữ liệu > minlength (đủ chữ in hoa, chữ số, ký tự đặc biệt)"}))
for tc in ("Login_114", "Login_222"):
    EDITS.append((LOGIN, tc, {"C": "1. Nhập dữ liệu = minlength (đủ chữ in hoa, chữ số, ký tự đặc biệt)"}))
for tc in ("Login_119", "Login_227"):
    EDITS.append((LOGIN, tc, {"C": "1. Nhập mật khẩu hợp lệ: có chữ in hoa, chữ thường, chữ số và ký tự đặc biệt"
                                   " (VD Abc@12345xyz)"}))
for tc in ("Login_120", "Login_228"):
    EDITS.append((LOGIN, tc, {"C": "1. Nhập mật khẩu chỉ gồm chữ số (VD 20262027202820)\n2. Nhấn Đăng ký",
                              "D": f'2. Thông báo "{NO_UPPER_SPECIAL}", đăng ký không thành công'}))
for tc in ("Login_121", "Login_229"):
    EDITS.append((LOGIN, tc, {"C": "1. Nhập mật khẩu không chứa chữ số (VD Abcdefgh!xyz)\n2. Nhấn Đăng ký",
                              "D": f'2. Thông báo "{NO_DIGIT}", đăng ký không thành công'}))

EDITS += [
    (PROFILE, "Profile_236", {"D": f'2. Hiển thị thông báo "{BLANK}", không đổi mật khẩu'}),
    (PROFILE, "Profile_244", {
        "C": f"1. Nhập html, encode: tài khoản có mật khẩu hiện tại chứa mã html (VD {HTML_PW}), nhập mật khẩu đó "
             "vào ô Mật khẩu hiện tại\n2. Nhập Mật khẩu mới hợp lệ, nhấn Đổi mật khẩu",
        "D": "1. Hệ thống cho phép nhập, không hiển thị cảnh báo. Đổi mật khẩu thành công, không thực thi mã "
             "html/script"}),
    (PROFILE, "Profile_254", {"D": SPACES_PROFILE}),
    (PROFILE, "Profile_275", {"D": SPACES_PROFILE}),
    (PROFILE, "Profile_262", {"C": f"1. Nhập html, encode (VD {HTML_PW})"}),
    (PROFILE, "Profile_283", {"C": f"1. Nhập html, encode (VD {HTML_PW})"}),
    (PROFILE, "Profile_267", {"D": f'1. Thông báo "{MIN}"'}),
    (PROFILE, "Profile_310", {"D": '2. Thông báo "Đã đổi mật khẩu. Các phiên đăng nhập khác đã bị đăng xuất."\n'
                                   "3. Đăng nhập được bằng mật khẩu mới, không đăng nhập được bằng mật khẩu cũ"}),
    (PROFILE, "Profile_311", {"D": '2. Thông báo "Mật khẩu hiện tại không đúng.", không đổi'}),
    (PROFILE, "Profile_312", {"D": f'2. Thông báo "{SAME}", không gửi yêu cầu đổi'}),
    (PROFILE, "Profile_313", {"D": f'2. Thông báo "{MIN}"'}),
    (RECRUITER, "Recruiter_758", {"D": f'1. Thông báo "{MIN}"'}),
]

# TC mới thêm cuối sheet: (sheet, tiêu đề nhóm, hàng mẫu tiêu đề, hàng mẫu TC, [(Mục đích, Các bước, Kết quả)])
NEW = [
    (LOGIN, "Chính sách mật khẩu khi đăng ký", 285, 293, [
        ("Kiểm tra gợi ý chính sách mật khẩu", "1. Mở màn hình Đăng ký\n2. Kiểm tra dòng gợi ý dưới ô Mật khẩu",
         f'2. Hiển thị "{HINT}"'),
        ("Kiểm tra mật khẩu thiếu chữ in hoa",
         "1. Nhập mật khẩu không có chữ in hoa (VD kho-doan-2026), các trường khác hợp lệ\n2. Nhấn Đăng ký",
         f'2. Thông báo "{NO_UPPER}", đăng ký không thành công'),
        ("Kiểm tra mật khẩu thiếu ký tự đặc biệt",
         "1. Nhập mật khẩu không có ký tự đặc biệt (VD SecurePass2026), các trường khác hợp lệ\n2. Nhấn Đăng ký",
         f'2. Thông báo "{NO_SPECIAL}", đăng ký không thành công'),
        ("Kiểm tra dấu cách không được tính là ký tự đặc biệt",
         "1. Nhập mật khẩu chỉ dùng dấu cách để phân cách (VD Secure pass 2026)\n2. Nhấn Đăng ký",
         f'2. Thông báo "{NO_SPECIAL}", đăng ký không thành công'),
        ("Kiểm tra mật khẩu thiếu nhiều thành phần",
         "1. Nhập mật khẩu chỉ gồm chữ thường (VD khodoanlam)\n2. Nhấn Đăng ký",
         f'2. Thông báo "{TOO_SIMPLE}", đăng ký không thành công'),
        ("Kiểm tra mật khẩu chứa tên tài khoản",
         "1. Nhập Email có phần trước @ là cucle, Mật khẩu chứa tên tài khoản (VD Cuc.Le@2026 – không phân biệt "
         "hoa thường, bỏ dấu chấm/gạch)\n2. Nhấn Đăng ký",
         f'2. Thông báo "{USERNAME}", đăng ký không thành công'),
        ("Kiểm tra mật khẩu trùng Email",
         "1. Nhập Mật khẩu giống hệt Email (khác chữ hoa/thường)\n2. Nhấn Đăng ký",
         f'2. Thông báo "{USERNAME}", đăng ký không thành công'),
        ("Kiểm tra tên tài khoản ngắn (dưới 3 ký tự)",
         "1. Nhập Email có phần trước @ là an, Mật khẩu có chứa an nhưng không trùng khớp (VD Bánh-an!2026)\n"
         "2. Nhấn Đăng ký",
         "2. Đăng ký thành công (tên tài khoản dưới 3 ký tự chỉ bị chặn khi mật khẩu trùng khớp hoàn toàn)"),
        ("Kiểm tra mật khẩu Tiếng Việt có dấu hợp lệ",
         "1. Nhập mật khẩu Tiếng Việt có dấu, đủ chữ in hoa, chữ số, ký tự đặc biệt (VD Đà-Lạt#2026)\n2. Nhấn Đăng ký",
         "2. Đăng ký thành công. Hệ thống chuyển tới màn hình Trang chủ tương ứng với tài khoản"),
        ("Kiểm tra chính sách mật khẩu khi đăng ký Nhà tuyển dụng",
         "1. Chọn vai trò Nhà tuyển dụng\n2. Nhập Email có phần trước @ là cucle, Mật khẩu Cuc.Le@2026\n"
         "3. Nhấn Đăng ký",
         f'3. Thông báo "{USERNAME}", đăng ký không thành công'),
    ]),
    (PROFILE, "Chính sách mật khẩu và thời điểm đổi mật khẩu gần nhất", 342, 372, [
        ("Kiểm tra gợi ý chính sách mật khẩu mới", "1. Kiểm tra dòng gợi ý dưới ô Mật khẩu mới",
         f'1. Hiển thị "{NEW_HINT}"'),
        ("Kiểm tra mật khẩu mới thiếu chữ in hoa",
         "1. Nhập Mật khẩu mới không có chữ in hoa (VD doi-mat-khau-2026)\n2. Nhấn Đổi mật khẩu",
         f'2. Thông báo "{NO_UPPER}", không gửi yêu cầu đổi'),
        ("Kiểm tra mật khẩu mới thiếu chữ số",
         "1. Nhập Mật khẩu mới không có chữ số (VD Doi-Mat-Khau!)\n2. Nhấn Đổi mật khẩu",
         f'2. Thông báo "{NO_DIGIT}", không gửi yêu cầu đổi'),
        ("Kiểm tra mật khẩu mới thiếu ký tự đặc biệt",
         "1. Nhập Mật khẩu mới không có ký tự đặc biệt (VD DoiMatKhau2026)\n2. Nhấn Đổi mật khẩu",
         f'2. Thông báo "{NO_SPECIAL}", không gửi yêu cầu đổi'),
        ("Kiểm tra mật khẩu mới chứa tên tài khoản",
         "1. Nhập Mật khẩu mới chứa phần trước @ của email tài khoản\n2. Nhấn Đổi mật khẩu",
         f'2. Thông báo "{USERNAME}", không đổi'),
        ("Kiểm tra dùng lại mật khẩu vừa bị thay",
         "1. Đổi mật khẩu A sang B thành công\n2. Đổi tiếp từ B về A",
         f'2. Thông báo "{REUSED}", không đổi'),
        ("Kiểm tra dùng lại mật khẩu của các lần đổi trước trong 30 ngày",
         "1. Đổi mật khẩu A sang B, rồi B sang C\n2. Đổi từ C về A",
         f'2. Thông báo "{REUSED}", không đổi'),
        ("Kiểm tra dùng lại mật khẩu cũ đã quá 30 ngày",
         "1. Tài khoản có mật khẩu A bị thay cách đây hơn 30 ngày\n2. Đổi mật khẩu về A",
         "2. Đổi mật khẩu thành công; bản ghi lịch sử mật khẩu quá 30 ngày bị xóa"),
        ("Kiểm tra thời điểm đổi mật khẩu gần nhất khi chưa đổi",
         f"1. Tài khoản mới đăng ký, chưa đổi mật khẩu\n2. Gọi API {API}",
         "2. API trả 200, last_changed_at = null"),
        ("Kiểm tra thời điểm đổi mật khẩu gần nhất sau khi đổi",
         f"1. Đổi mật khẩu thành công trên màn hình Hồ sơ cá nhân\n2. Gọi API {API}",
         "2. last_changed_at = thời điểm vừa đổi (lệch không quá 1 phút), định dạng ISO 8601 múi giờ +07:00"),
        ("Kiểm tra thời điểm đổi mật khẩu gần nhất sau nhiều lần đổi",
         f"1. Đổi mật khẩu 2 lần liên tiếp\n2. Gọi API {API} sau mỗi lần đổi",
         "2. last_changed_at cập nhật theo lần đổi mới nhất (lần 2 sau lần 1)"),
        ("Kiểm tra thời điểm đổi mật khẩu khi đổi thất bại",
         f"1. Đổi mật khẩu thất bại (sai mật khẩu hiện tại, mật khẩu đã dùng trong 30 ngày)\n2. Gọi API {API}",
         "2. last_changed_at không thay đổi"),
        ("Kiểm tra API thời điểm đổi mật khẩu khi chưa đăng nhập",
         f"1. Gọi API {API} không kèm access token",
         "1. API trả 401, không trả thông tin mật khẩu"),
        ("Kiểm tra API thời điểm đổi mật khẩu theo từng tài khoản",
         f"1. Tài khoản A đổi mật khẩu\n2. Tài khoản B (chưa đổi) gọi API {API}",
         "2. Tài khoản B nhận last_changed_at = null, không thấy dữ liệu của A"),
    ]),
    (RECRUITER, "Chính sách mật khẩu và thời điểm đổi mật khẩu gần nhất", 866, 879, [
        ("Kiểm tra đổi mật khẩu khi mật khẩu mới chứa tên tài khoản",
         "1. Nhập Mật khẩu mới chứa phần trước @ của email tài khoản\n2. Nhấn Đổi mật khẩu",
         f'2. Thông báo "{USERNAME}", không đổi'),
        ("Kiểm tra đổi mật khẩu khi dùng lại mật khẩu trong 30 ngày",
         "1. Đổi mật khẩu A sang B thành công\n2. Đổi tiếp từ B về A",
         f'2. Thông báo "{REUSED}", không đổi'),
        ("Kiểm tra thời điểm đổi mật khẩu gần nhất",
         f"1. Đổi mật khẩu thành công trên màn hình Tài khoản\n2. Gọi API {API}",
         "2. last_changed_at = thời điểm vừa đổi (lệch không quá 1 phút)"),
    ]),
]

if __name__ == "__main__":
    out = {
        "edits": [{"sheet": s, "id": i, "cells": c} for s, i, c in EDITS],
        "new": [{"sheet": s, "heading": h, "heading_src": hs, "row_src": rs,
                 "rows": [{"B": b, "C": c, "D": d} for b, c, d in rows]} for s, h, hs, rs, rows in NEW],
    }
    Path(__file__).with_suffix(".json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(len(EDITS), "edits;", sum(len(n[4]) for n in NEW), "new TCs")
