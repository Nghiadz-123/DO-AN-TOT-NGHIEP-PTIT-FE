import { cleanParams, toInvitation, toPage, toSentInvitation } from './adapters'
import axiosClient from './axiosClient'

const EMPLOYER = '/employer/invitations/'
const CANDIDATE = '/candidate/invitations/'

const invitationApi = {
  send: async ({ candidateId, jobId, message }) =>
    toSentInvitation(await axiosClient.post(EMPLOYER, { candidate_id: candidateId, job_id: jobId, message })),
  getSent: async ({ status, jobId, keyword, page, pageSize } = {}) =>
    toPage(
      await axiosClient.get(EMPLOYER, {
        params: cleanParams({ status, job_id: jobId, q: keyword, page, page_size: pageSize }),
      }),
      toSentInvitation,
    ),
  withdraw: (id) => axiosClient.delete(`${EMPLOYER}${id}/`),

  getMine: async ({ status, page, pageSize } = {}) =>
    toPage(await axiosClient.get(CANDIDATE, { params: cleanParams({ status, page, page_size: pageSize }) }), toInvitation),
  markRead: async (id) => toInvitation(await axiosClient.post(`${CANDIDATE}${id}/read/`)),
  decline: async (id) => toInvitation(await axiosClient.post(`${CANDIDATE}${id}/decline/`)),
  getUnreadCount: async () => (await axiosClient.get(`${CANDIDATE}summary/`)).unread,
}

export default invitationApi
