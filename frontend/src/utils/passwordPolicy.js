// Chính sách mật khẩu, khớp với AUTH_PASSWORD_VALIDATORS ở backend (apps/accounts/validators.py).
// Kiểm tra ở đây chỉ để báo lỗi sớm; backend vẫn kiểm tra lại, kèm các quy tắc chỉ máy chủ biết:
// mật khẩu quá phổ biến, quá giống họ tên / email, đã dùng trong 30 ngày gần đây.

export const PASSWORD_MIN_LENGTH = 8
export const PASSWORD_HISTORY_DAYS = 30

export const PASSWORD_HINT =
  'Tối thiểu 8 ký tự, gồm chữ in hoa, chữ số và ký tự đặc biệt; không chứa tên tài khoản (phần trước @ của email).'
export const NEW_PASSWORD_HINT = `${PASSWORD_HINT} Không trùng mật khẩu đã dùng trong ${PASSWORD_HISTORY_DAYS} ngày gần đây.`

// Giống unicodedata.category ở backend: Lu = chữ in hoa, Nd = chữ số, P/S = dấu câu / ký hiệu (dấu cách không tính)
const RULES = [
  ['một chữ in hoa', /\p{Lu}/u],
  ['một chữ số', /\p{Nd}/u],
  ['một ký tự đặc biệt', /[\p{P}\p{S}]/u],
]

const lettersAndDigits = (value) => value.toLowerCase().replace(/[^\p{L}\p{N}]/gu, '')

const joinVi = (items) => (items.length === 1 ? items[0] : `${items.slice(0, -1).join(', ')} và ${items.at(-1)}`)

// Trả về thông báo lỗi đầu tiên (cùng câu chữ với backend), hoặc '' nếu mật khẩu hợp lệ
export function getPasswordError(password, email = '') {
  if (password.length < PASSWORD_MIN_LENGTH) return `Mật khẩu phải có ít nhất ${PASSWORD_MIN_LENGTH} ký tự.`

  const missing = RULES.filter(([, pattern]) => !pattern.test(password)).map(([label]) => label)
  if (missing.length) return `Mật khẩu phải chứa ít nhất ${joinVi(missing)}.`

  const normalizedEmail = email.trim().toLowerCase()
  if (normalizedEmail) {
    const username = lettersAndDigits(normalizedEmail.split('@')[0])
    const normalized = lettersAndDigits(password)
    if (
      password.trim().toLowerCase() === normalizedEmail ||
      (username && normalized === username) ||
      (username.length >= 3 && normalized.includes(username))
    ) {
      return 'Mật khẩu không được giống hoặc chứa tên tài khoản (phần trước @ của email).'
    }
  }
  return ''
}
