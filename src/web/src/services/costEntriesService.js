import api from './api'

export const costEntriesService = {
  list: async (projectId, limit = 100, offset = 0) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.get('/cost-entries', {
      params: { 
        user_id: userId, 
        project_id: projectId, 
        limit, 
        offset 
      }
    })
    return response.data
  },

  listHome: async (projectId, limit = 100, offset = 0) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.get('/home/cost-entries', {
      params: { 
        user_id: userId, 
        project_id: projectId, 
        limit, 
        offset 
      }
    })
    return response.data
  },

  create: async (projectId, payload) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.post('/cost-entries', {
      user_id: userId,
      project_id: projectId,
      ...payload
    })
    return response.data
  },

  update: async (entryId, payload) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    const response = await api.patch(`/cost-entries/${entryId}`, {
      user_id: userId,
      ...payload
    })
    return response.data
  },

  delete: async (entryId) => {
    const userId = localStorage.getItem('user_id')
    if (!userId) throw new Error('Usuário não autenticado')
    
    await api.delete(`/cost-entries/${entryId}`, {
      params: { user_id: userId }
    })
  }
}