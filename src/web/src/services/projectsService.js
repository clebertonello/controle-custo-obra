import api from './api'

export const projectsService = {
  list: async (limit = 100, offset = 0) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.post('/projects/list', {
      user_id: userId
    }, {
      params: { limit, offset }
    })
    return response.data
  },

  create: async (projectData) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.post('/projects', {
      user_id: userId,
      ...projectData
    })
    return response.data
  },

  getById: async (projectId) => {
    const response = await api.get(`/projects/${projectId}`)
    return response.data
  },

  update: async (projectId, projectData) => {
    const response = await api.patch(`/projects/${projectId}`, projectData)
    return response.data
  }
}