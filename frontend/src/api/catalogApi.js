import axiosClient from './axiosClient'

const catalogApi = {
  getLocations: () => axiosClient.get('/catalog/locations/'),
  getIndustries: () => axiosClient.get('/catalog/industries/'),
  searchSkills: (search) => axiosClient.get('/catalog/skills/', { params: { search } }),
}

export default catalogApi
