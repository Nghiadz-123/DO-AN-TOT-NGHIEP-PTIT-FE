import { cleanParams, toCVAnalysis, toJobRecommendation } from './adapters'
import axiosClient from './axiosClient'

const cvBase = (cvId) => `/candidate/cvs/${cvId}`

const aiApi = {
  getAnalyses: async () => (await axiosClient.get('/candidate/cv-analyses/')).map(toCVAnalysis),

  scoreCv: async (cvId) => toCVAnalysis(await axiosClient.post(`${cvBase(cvId)}/analysis/score/`)),
  suggestCv: async (cvId) => toCVAnalysis(await axiosClient.post(`${cvBase(cvId)}/analysis/suggestions/`)),

  getRecommendedJobs: async (cvId, { limit } = {}) =>
    (await axiosClient.get(`${cvBase(cvId)}/recommended-jobs/`, { params: cleanParams({ limit }) })).map(
      toJobRecommendation,
    ),
  evaluateJob: async (cvId, jobId) =>
    toJobRecommendation(await axiosClient.post(`${cvBase(cvId)}/recommended-jobs/${jobId}/evaluate/`)),
}

export default aiApi
