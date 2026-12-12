import { fileTitle } from '@/utils/file'
import { toCV } from './adapters'
import axiosClient, { fetchFile } from './axiosClient'

const BASE = '/candidate/cvs/'

const multipart = (onProgress) => ({
  headers: { 'Content-Type': 'multipart/form-data' },
  onUploadProgress: onProgress && ((e) => e.total && onProgress(Math.round((e.loaded * 100) / e.total))),
})

const cvApi = {
  getMine: async () => (await axiosClient.get(BASE)).map(toCV),
  getById: async (id) => toCV(await axiosClient.get(`${BASE}${id}/`)),

  upload: async (file, { title = '', isDefault = false, onProgress } = {}) => {
    const data = new FormData()
    data.append('file', file)
    data.append('title', title.trim() || fileTitle(file.name))
    data.append('is_default', isDefault)
    return toCV(await axiosClient.post(BASE, data, multipart(onProgress)))
  },
  rename: async (id, title) => toCV(await axiosClient.patch(`${BASE}${id}/`, { title: title.trim() })),

  setDefault: async (id) => toCV(await axiosClient.post(`${BASE}${id}/set-default/`)),
  reparse: async (id) => toCV(await axiosClient.post(`${BASE}${id}/reparse/`)),
  download: (id) => fetchFile(`${BASE}${id}/file/`, { download: 1 }),
  view: (id) => fetchFile(`${BASE}${id}/file/`),
  remove: (id) => axiosClient.delete(`${BASE}${id}/`),

  matchJob: (cvId, jobId) => axiosClient.get(`${BASE}${cvId}/match/${jobId}/`),
}

export default cvApi
