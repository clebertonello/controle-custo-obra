import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { authService } from '../services/authService'
import { projectsService } from '../services/projectsService'
import '../styles/Dashboard.css'

export function Dashboard() {
  const [projects, setProjects] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showNewProject, setShowNewProject] = useState(false)
  const [formData, setFormData] = useState({
    name: '',
    kind: 'other',
    status: 'active',
    address: '',
    start_date: '',
    end_date: '',
    budget_total: '',
    notes: ''
  })
  const navigate = useNavigate()

  useEffect(() => {
    let isMounted = true

    const loadProjects = async () => {
      try {
        setLoading(true)
        const data = await projectsService.list()
        if (isMounted) {
          setProjects(data)
        }
      } catch (err) {
        if (isMounted) {
          setError('Erro ao carregar projetos')
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    loadProjects()

    return () => {
      isMounted = false
    }
  }, [])

  const handleChange = (e) => {
    const { name, value } = e.target
    setFormData(prev => ({
      ...prev,
      [name]: value
    }))
  }

  const handleCreateProject = async (e) => {
    e.preventDefault()
    try {
      const projectPayload = {
        ...formData,
        budget_total: formData.budget_total ? parseFloat(formData.budget_total) : null,
        start_date: formData.start_date || null,
        end_date: formData.end_date || null
      }
      await projectsService.create(projectPayload)
      setFormData({
        name: '',
        kind: 'other',
        status: 'active',
        address: '',
        start_date: '',
        end_date: '',
        budget_total: '',
        notes: ''
      })
      setShowNewProject(false)
      const data = await projectsService.list()
      setProjects(data)
    } catch (err) {
      setError('Erro ao criar projeto')
    }
  }

  const handleLogout = () => {
    authService.logout()
    navigate('/login')
  }

  return (
    <div className="dashboard-container">
      <header className="dashboard-header">
        <h1>Dashboard</h1>
        <button onClick={handleLogout} className="btn-logout">
          Sair
        </button>
      </header>

      <main className="dashboard-main">
        <section className="projects-section">
          <div className="section-header">
            <h2>Minhas Obras</h2>
            <button
              onClick={() => setShowNewProject(!showNewProject)}
              className="btn-primary"
            >
              + Nova Obra
            </button>
          </div>

          {showNewProject && (
            <form onSubmit={handleCreateProject} className="new-project-form">
              <div className="form-group">
                <label htmlFor="name">Nome da Obra *</label>
                <input
                  id="name"
                  type="text"
                  name="name"
                  value={formData.name}
                  onChange={handleChange}
                  placeholder="Ex: Reforma da cozinha"
                  required
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="kind">Tipo de Obra</label>
                  <select
                    id="kind"
                    name="kind"
                    value={formData.kind}
                    onChange={handleChange}
                  >
                    <option value="residential">Residencial</option>
                    <option value="commercial">Comercial</option>
                    <option value="reform">Reforma</option>
                    <option value="other">Outro</option>
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="status">Status</label>
                  <select
                    id="status"
                    name="status"
                    value={formData.status}
                    onChange={handleChange}
                  >
                    <option value="active">Ativo</option>
                    <option value="paused">Pausado</option>
                    <option value="finished">Concluído</option>
                    <option value="archived">Arquivado</option>
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label htmlFor="address">Endereço</label>
                <input
                  id="address"
                  type="text"
                  name="address"
                  value={formData.address}
                  onChange={handleChange}
                  placeholder="Ex: Rua das Flores, 123"
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="start_date">Data de Início</label>
                  <input
                    id="start_date"
                    type="date"
                    name="start_date"
                    value={formData.start_date}
                    onChange={handleChange}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="end_date">Data de Término</label>
                  <input
                    id="end_date"
                    type="date"
                    name="end_date"
                    value={formData.end_date}
                    onChange={handleChange}
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="budget_total">Orçamento Total</label>
                  <input
                    id="budget_total"
                    type="number"
                    name="budget_total"
                    value={formData.budget_total}
                    onChange={handleChange}
                    placeholder="0.00"
                    step="0.01"
                  />
                </div>
              </div>

              <div className="form-group">
                <label htmlFor="notes">Observações</label>
                <textarea
                  id="notes"
                  name="notes"
                  value={formData.notes}
                  onChange={handleChange}
                  placeholder="Adicione notas sobre a obra"
                  rows="3"
                />
              </div>

              <div className="form-actions">
                <button type="submit" className="btn-primary">
                  Criar Obra
                </button>
                <button
                  type="button"
                  onClick={() => setShowNewProject(false)}
                  className="btn-secondary"
                >
                  Cancelar
                </button>
              </div>
            </form>
          )}

          {error && <div className="error-message">{error}</div>}

          {loading ? (
            <p>Carregando...</p>
          ) : projects.length === 0 ? (
            <p className="empty-state">Nenhuma obra cadastrada</p>
          ) : (
            <div className="projects-grid">
              {projects.map((project) => (
                <div
                  key={project.id}
                  className="project-card"
                  onClick={() => navigate(`/project/${project.id}`)}
                >
                  <h3>{project.name}</h3>
                  <div className="card-info">
                    <small><strong>Tipo:</strong> {project.kind}</small>
                    <small><strong>Status:</strong> {project.status}</small>
                  </div>
                  {project.address && <small>{project.address}</small>}
                  <small className="created-date">
                    Criado em: {new Date(project.created_at).toLocaleDateString('pt-BR')}
                  </small>
                </div>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}