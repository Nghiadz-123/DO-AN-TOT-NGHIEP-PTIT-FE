import { toCV } from './adapters'
import axiosClient from './axiosClient'

const BASE = '/candidate/cv-builder/'
const NOT_FOUND_MESSAGE = 'Không tìm thấy API lưu CV. Hãy khởi động lại Django từ thư mục BE/backend rồi chạy migrate.'

const toDocument = (dto) => ({ content: dto.content, updatedAt: dto.updated_at, cv: dto.cv ? toCV(dto.cv) : null })

const withNotFoundMessage = async (request) => {
  try {
    return await request()
  } catch (error) {
    if (error.response?.status === 404) error.message = NOT_FOUND_MESSAGE
    throw error
  }
}

const cvBuilderApi = {
  getMine: () =>
    withNotFoundMessage(async () => {
      const result = await axiosClient.get(BASE)
      return result.content ? toDocument(result) : null
    }),
  save: (content) => withNotFoundMessage(async () => toDocument(await axiosClient.put(BASE, { content }))),
}

export default cvBuilderApi
