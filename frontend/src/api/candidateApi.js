import { fromCandidateProfileForm, toCandidateProfile } from './adapters'
import axiosClient from './axiosClient'

const candidateApi = {
  getProfile: async () => toCandidateProfile(await axiosClient.get('/candidate/profile/')),
  updateProfile: async (form) =>
    toCandidateProfile(await axiosClient.patch('/candidate/profile/', fromCandidateProfileForm(form))),
  setPublic: async (isPublic) => toCandidateProfile(await axiosClient.patch('/candidate/profile/', { is_public: isPublic })),
}

export default candidateApi
