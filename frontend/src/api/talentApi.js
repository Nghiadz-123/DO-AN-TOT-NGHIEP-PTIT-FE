import { cleanParams, toPage, toTalent, toTalentProfile } from './adapters'
import axiosClient, { fetchFile } from './axiosClient'

const toQuery = ({ keyword, minScore, hideApplied, page, pageSize } = {}) =>
  cleanParams({ q: keyword, min_score: minScore || null, hide_applied: hideApplied || null, page, page_size: pageSize })

const talentApi = {
  getPool: async ({ keyword, locationId, level, page, pageSize } = {}) =>
    toPage(
      await axiosClient.get('/employer/talents/', {
        params: cleanParams({ q: keyword, location_id: locationId, level, page, page_size: pageSize }),
      }),
      toTalentProfile,
    ),
  getSuggested: async (jobId, params) =>
    toPage(await axiosClient.get(`/employer/jobs/${jobId}/suggested-candidates/`, { params: toQuery(params) }), toTalent),
  viewCv: (candidateId) => fetchFile(`/employer/talents/${candidateId}/cv/`),
  downloadCv: (candidateId) => fetchFile(`/employer/talents/${candidateId}/cv/`, { download: 1 }),
}

export default talentApi
