"""Chính sách mật khẩu + thời điểm đổi mật khẩu gần nhất (KBKTCN, các nhóm "Chính sách mật khẩu ...").

- Đăng ký (sheet "Đăng nhập, Đăng ký"): Login_257..266
- Đổi mật khẩu ở Hồ sơ cá nhân (sheet "Hồ sơ cá nhân"): Profile_324..337
- Đổi mật khẩu ở Tài khoản nhà tuyển dụng (sheet "Nhà tuyển dụng"): Recruiter_767..769

Nguồn quy tắc: BE apps/accounts/validators.py (AUTH_PASSWORD_VALIDATORS), FE src/utils/passwordPolicy.js
(FE chặn sớm độ dài / độ phức tạp / tên tài khoản; "đã dùng trong 30 ngày" chỉ backend biết).
Thời điểm đổi gần nhất: GET /api/v1/auth/password-last-changed/ -> {"last_changed_at": ISO 8601 | null}.

Mỗi test dùng tài khoản mới tạo qua API (không đụng tài khoản demo).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from playwright.sync_api import Page, expect

from pages.profile_page import ChangePasswordSection
from pages.recruiter_pages import RecruiterAccountForm
from pages.register_page import RegisterPage
from specs.registry import SCREENS
from utils.auth_api import PASSWORD_LAST_CHANGED, change_password, password_last_changed
from utils.data_loader import load_test_data
from utils.helpers import unique_suffix
from utils.register_data import valid_register_form

pytestmark = [pytest.mark.function, pytest.mark.password_policy]

REG = load_test_data("register.json")
MSG = REG["messages"]
POLICY = REG["password_policy"]

NEW_HINT = f"{MSG['password_hint']} Không trùng mật khẩu đã dùng trong 30 ngày gần đây."
REUSED = "Mật khẩu này đã được dùng trong 30 ngày gần đây. Vui lòng chọn mật khẩu khác."
CHANGED = "Đã đổi mật khẩu. Các phiên đăng nhập khác đã bị đăng xuất."
PASSWORD_B = "Doi-Lan-Hai#2026"
PASSWORD_C = "Doi-Lan-Ba#2026"
VN_TZ = timedelta(hours=7)  # TIME_ZONE = Asia/Ho_Chi_Minh
CLOCK_SKEW = timedelta(seconds=5)  # BE và máy chạy test cùng máy (local) – chỉ chừa sai số làm tròn


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _username_password(email: str) -> str:
    """Mật khẩu đủ chữ in hoa / chữ số / ký tự đặc biệt nhưng chứa tên tài khoản (phần trước @ của email)."""
    local = email.split("@", 1)[0]
    return f"{local[0].upper()}{local[1:]}!9"


def _changed_ok(pw: ChangePasswordSection, current: str, new: str):
    resp = pw.change(current, new)
    assert resp is not None and resp.ok, f"Đổi mật khẩu thất bại: {pw.messages()}"
    expect(pw.form_root.get_by_role("status")).to_have_text(CHANGED)
    return resp


def _assert_blocked(pw: ChangePasswordSection, resp, message: str) -> None:
    """Giao diện chặn (không gửi yêu cầu đổi) và hiển thị đúng câu thông báo."""
    assert resp is None, f"Mật khẩu vi phạm chính sách vẫn gửi yêu cầu đổi: {pw.messages()}"
    expect(pw.form_root.get_by_role("alert")).to_have_text(message)


def _assert_rejected_by_server(pw: ChangePasswordSection, resp, message: str) -> None:
    assert resp is not None, "Không gửi yêu cầu đổi mật khẩu (mong đợi backend từ chối)"
    assert resp.status == 400, f"Mong đợi 400, thực tế {resp.status}: {resp.text()[:300]}"
    assert message in resp.json()["errors"]["new_password"]
    expect(pw.form_root.get_by_role("alert")).to_have_text(message)


# ================================================================ Đăng ký (fixture open_register: tests/conftest.py)
@pytest.mark.register
@pytest.mark.testcase(POLICY["hint"])
def test_register_password_hint(open_register):
    """Login_257 - Dòng gợi ý dưới ô Mật khẩu nêu đủ chính sách mật khẩu."""
    expect(open_register("candidate").password_hint).to_have_text(MSG["password_hint"])


def _policy_email(case: dict) -> str:
    user = case.get("email_user")
    return f"{user}@auto{unique_suffix()}.example.com" if user else valid_register_form(case["role"])["email"]


@pytest.mark.register
@pytest.mark.parametrize("case", POLICY["cases"], ids=[c["tc"] for c in POLICY["cases"]])
def test_register_password_policy(open_register, settings, case, record_testcase):
    """Login_258..266 - Thiếu chữ in hoa / ký tự đặc biệt / nhiều thành phần, chứa tên tài khoản, trùng email:
    thông báo đúng câu, đăng ký không thành công. Tên tài khoản < 3 ký tự, mật khẩu Tiếng Việt có dấu: đăng ký được."""
    record_testcase(case["tc"])
    role = case["role"]
    email = _policy_email(case)
    password = case["password"]
    if password == "{EMAIL_MIXED_CASE}":  # trùng nguyên email, khác hoa thường (vẫn đủ in hoa / số / ký tự đặc biệt)
        password = email[0].upper() + email[1:]
    form = valid_register_form(role, email=email, password=password, confirm_password=password)
    reg = open_register(role)

    if case["message"] is None:
        response = reg.register_and_wait_api(form, role)
        assert response.status == 201, f"Mật khẩu hợp lệ '{password}' bị từ chối: {response.status} {response.text()}"
        expect(reg.page).not_to_have_url(RegisterPage.URL_PATTERN)
        return

    reg.fill_form(form)
    reg.submit()
    reg.wait_submit_outcome()
    expect(reg.page, f"Mật khẩu '{password}' vi phạm chính sách nhưng đăng ký thành công").to_have_url(
        RegisterPage.URL_PATTERN)
    expected = MSG[case["message"]]
    assert expected in reg.alert_text(), f"Mong đợi '{expected}', thực tế '{reg.alert_text()}'"


# ================================================================ Hồ sơ cá nhân – đổi mật khẩu
@pytest.fixture
def env(screen_env):
    return screen_env(SCREENS["profile"], fresh=True)


@pytest.fixture
def pw(env) -> ChangePasswordSection:
    return env.open().password


@pytest.mark.profile
@pytest.mark.testcase("Profile_324")
def test_profile_324_new_password_hint(pw):
    """Profile_324 - Gợi ý dưới ô Mật khẩu mới: chính sách + không trùng mật khẩu đã dùng trong 30 ngày."""
    expect(pw.hint).to_have_text(NEW_HINT)


@pytest.mark.profile
@pytest.mark.parametrize("tc_id, new, message", [
    ("Profile_325", "doi-mat-khau-2026", MSG["password_no_upper"]),
    ("Profile_326", "Doi-Mat-Khau!", MSG["password_no_digit"]),
    ("Profile_327", "DoiMatKhau2026", MSG["password_no_special"]),
])
def test_profile_new_password_complexity(pw, env, tc_id, new, message, record_testcase):
    """Profile_325..327 - Mật khẩu mới thiếu chữ in hoa / chữ số / ký tự đặc biệt: thông báo, không gửi yêu cầu đổi."""
    record_testcase(tc_id)
    _assert_blocked(pw, pw.change(env.client.password, new), message)


@pytest.mark.profile
@pytest.mark.testcase("Profile_328")
def test_profile_328_new_password_contains_username(pw, env):
    """Profile_328 - Mật khẩu mới chứa phần trước @ của email: thông báo, không đổi."""
    _assert_blocked(pw, pw.change(env.client.password, _username_password(env.client.email)),
                    MSG["password_contains_username"])


@pytest.mark.profile
@pytest.mark.testcase("Profile_329")
def test_profile_329_reuse_previous_password(pw, env):
    """Profile_329 - Đổi A -> B thành công, đổi tiếp B -> A: "đã được dùng trong 30 ngày gần đây", không đổi."""
    a = env.client.password
    _changed_ok(pw, a, PASSWORD_B)
    env.client.password = PASSWORD_B
    _assert_rejected_by_server(pw, pw.change(PASSWORD_B, a), REUSED)


@pytest.mark.profile
@pytest.mark.testcase("Profile_330")
def test_profile_330_reuse_any_recent_password(pw, env):
    """Profile_330 - Đổi A -> B -> C (qua API), rồi C -> A trên giao diện: bị từ chối."""
    client = env.client
    a = client.password
    change_password(client.api, client.access, a, PASSWORD_B)
    change_password(client.api, client.access, PASSWORD_B, PASSWORD_C)
    client.password = PASSWORD_C
    _assert_rejected_by_server(pw, pw.change(PASSWORD_C, a), REUSED)


@pytest.mark.profile
@pytest.mark.testcase("Profile_331")
def test_profile_331_reuse_after_30_days():
    """Profile_331 - Mật khẩu cũ quá 30 ngày được dùng lại."""
    pytest.skip("MANUAL: cần lùi thời gian bản ghi password_history quá 30 ngày (không làm được qua giao diện / API); "
                "đã kiểm bằng unit test backend test_can_reuse_password_after_30_days")


# ---------------------------------------------------------------- thời điểm đổi mật khẩu gần nhất (API)
@pytest.mark.profile
@pytest.mark.testcase("Profile_332")
def test_profile_332_last_changed_null_before_change(env):
    """Profile_332 - Tài khoản mới, chưa đổi mật khẩu: API trả 200, last_changed_at = null."""
    assert password_last_changed(env.client) is None


@pytest.mark.profile
@pytest.mark.testcase("Profile_333")
def test_profile_333_last_changed_after_change(pw, env):
    """Profile_333 - Đổi mật khẩu trên giao diện: last_changed_at = thời điểm vừa đổi (ISO 8601, múi giờ +07:00)."""
    before = _now()
    _changed_ok(pw, env.client.password, PASSWORD_B)
    after = _now()
    env.client.password = PASSWORD_B

    changed_at = password_last_changed(env.client)
    assert changed_at is not None, "Đã đổi mật khẩu nhưng API trả last_changed_at = null"
    assert changed_at.utcoffset() == VN_TZ, f"Múi giờ {changed_at.utcoffset()} (mong đợi +07:00)"
    assert before - CLOCK_SKEW <= changed_at <= after + CLOCK_SKEW, \
        f"Thời điểm đổi {changed_at.isoformat()} nằm ngoài [{before.isoformat()}, {after.isoformat()}]"


@pytest.mark.profile
@pytest.mark.testcase("Profile_334")
def test_profile_334_last_changed_follows_latest_change(pw, env):
    """Profile_334 - Đổi 2 lần liên tiếp: last_changed_at cập nhật theo lần đổi mới nhất."""
    _changed_ok(pw, env.client.password, PASSWORD_B)
    env.client.password = PASSWORD_B
    first = password_last_changed(env.client)

    _changed_ok(pw, PASSWORD_B, PASSWORD_C)
    env.client.password = PASSWORD_C
    second = password_last_changed(env.client)

    assert first is not None and second is not None
    assert second > first, f"Lần đổi 2 ({second.isoformat()}) không sau lần 1 ({first.isoformat()})"


@pytest.mark.profile
@pytest.mark.testcase("Profile_335")
def test_profile_335_failed_change_keeps_last_changed(pw, env):
    """Profile_335 - Đổi thất bại (sai mật khẩu hiện tại, dùng lại mật khẩu trong 30 ngày): last_changed_at không đổi."""
    a = env.client.password
    _changed_ok(pw, a, PASSWORD_B)
    env.client.password = PASSWORD_B
    expected = password_last_changed(env.client)

    wrong_current = pw.change("Sai-Mat-Khau#2026", PASSWORD_C)
    assert wrong_current is not None and wrong_current.status == 400
    _assert_rejected_by_server(pw, pw.change(PASSWORD_B, a), REUSED)

    assert password_last_changed(env.client) == expected


@pytest.mark.profile
@pytest.mark.testcase("Profile_336")
def test_profile_336_last_changed_requires_login(api_request):
    """Profile_336 - Gọi API không kèm access token: 401, không trả thông tin mật khẩu."""
    resp = api_request.get(PASSWORD_LAST_CHANGED)
    assert resp.status == 401, f"Mong đợi 401, thực tế {resp.status}: {resp.text()[:200]}"
    assert "last_changed_at" not in resp.text()


@pytest.mark.profile
@pytest.mark.testcase("Profile_337")
def test_profile_337_last_changed_is_per_account(env, candidate_factory):
    """Profile_337 - Tài khoản A đổi mật khẩu; tài khoản B (chưa đổi) vẫn nhận last_changed_at = null."""
    a = env.client
    change_password(a.api, a.access, a.password, PASSWORD_B)
    a.password = PASSWORD_B
    assert password_last_changed(a) is not None

    b = candidate_factory()
    assert password_last_changed(b) is None


# ================================================================ Tài khoản nhà tuyển dụng – đổi mật khẩu
@pytest.fixture
def employer(employer_factory):
    return employer_factory()


@pytest.fixture
def account(login_as, employer, page: Page, settings) -> RecruiterAccountForm:
    login_as(employer)
    po = RecruiterAccountForm(page, settings)
    po.env = type("Env", (), {"client": employer, "data": {}, "fixtures": None})()
    return po.open()


@pytest.mark.recruiter
@pytest.mark.testcase("Recruiter_767")
def test_recruiter_767_new_password_contains_username(account, employer):
    """Recruiter_767 - Mật khẩu mới chứa phần trước @ của email: thông báo, không đổi."""
    _assert_blocked(account.password, account.password.change(employer.password, _username_password(employer.email)),
                    MSG["password_contains_username"])


@pytest.mark.recruiter
@pytest.mark.testcase("Recruiter_768")
def test_recruiter_768_reuse_previous_password(account, employer):
    """Recruiter_768 - Đổi A -> B, rồi B -> A: "đã được dùng trong 30 ngày gần đây", không đổi."""
    a = employer.password
    _changed_ok(account.password, a, PASSWORD_B)
    employer.password = PASSWORD_B
    _assert_rejected_by_server(account.password, account.password.change(PASSWORD_B, a), REUSED)


@pytest.mark.recruiter
@pytest.mark.testcase("Recruiter_769")
def test_recruiter_769_last_changed_after_change(account, employer):
    """Recruiter_769 - Đổi mật khẩu trên màn hình Tài khoản: API trả thời điểm vừa đổi."""
    assert password_last_changed(employer) is None
    before = _now()
    _changed_ok(account.password, employer.password, PASSWORD_B)
    after = _now()
    employer.password = PASSWORD_B

    changed_at = password_last_changed(employer)
    assert changed_at is not None and before - CLOCK_SKEW <= changed_at <= after + CLOCK_SKEW, \
        f"Thời điểm đổi {changed_at} nằm ngoài [{before.isoformat()}, {after.isoformat()}]"
