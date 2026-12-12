import { cleanParams, fromJobForm, toDashboard, toJob, toPage } from './adapters'
import axiosClient from './axiosClient'

const toPublicQuery = ({ keyword, company, industry, location, type, level, posted, page, pageSize } = {}) =>
  cleanParams({
    q: keyword, company, industry, location, job_type: type, level, posted_within: posted, page, page_size: pageSize,
  })

const toEmployerQuery = ({ status, keyword, ordering, page, pageSize } = {}) =>
  cleanParams({ status, q: keyword, ordering, page, page_size: pageSize })

const jobApi = {
  getAll: async (params) => toPage(await axiosClient.get('/jobs/', { params: toPublicQuery(params) }), toJob),
  getById: async (id) => toJob(await axiosClient.get(`/jobs/${id}/`)),

  getMine: async (params) => toPage(await axiosClient.get('/employer/jobs/', { params: toEmployerQuery(params) }), toJob),
  getMineById: async (id) => toJob(await axiosClient.get(`/employer/jobs/${id}/`)),
  create: async (form, { publish = false } = {}) =>
    toJob(await axiosClient.post('/employer/jobs/', { ...fromJobForm(form), status: publish ? 'published' : 'draft' })),
  update: async (id, form) => toJob(await axiosClient.patch(`/employer/jobs/${id}/`, fromJobForm(form))),
  remove: (id) => axiosClient.delete(`/employer/jobs/${id}/`),
  changeStatus: async (id, action) => toJob(await axiosClient.post(`/employer/jobs/${id}/${action}/`)),
  getRecruiterStats: async () => toDashboard(await axiosClient.get('/employer/dashboard/')),
}

export default jobApi
