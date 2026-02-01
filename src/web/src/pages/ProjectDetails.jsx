import { useState, useEffect } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { projectsService } from '../services/projectsService'
import { costEntriesService } from '../services/costEntriesService'
import '../styles/ProjectDetails.css'

export function ProjectDetails() {
  const { projectId } = useParams()
  const navigate = useNavigate()
  const [project, setProject] = useState(null)
  const [costEntries, setCostEntries] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showNewEntry, setShowNewEntry] = useState(false)
  const [formData, setFormData] = useState({
    entry_date: new Date().toISOString().split('T')[0],
    entry_type: 'goods',
    description: '',
    quantity: '',
    unit_price: '',
    total_price: '',
    category_name: '',
    payment_method: 'pix',
    vendor_name: ''
  })

  useEffect(() => {
    let isMounted = true

    const loadData = async () => {
      try {
        setLoading(true)
        const [projectData, entriesData] = await Promise.all([
          projectsService.getById(projectId),
          costEntriesService.list(projectId)
        ])
        if (isMounted) {
          setProject(projectData)
          setCostEntries(entriesData)
        }
      } catch (err) {
        if (isMounted) {
          setError('Erro ao carregar dados do projeto')
        }
      } finally {
        if (isMounted) {
          setLoading(false)
        }
      }
    }

    loadData()

    return () => {
      isMounted = false
    }
  }, [projectId])

  const handleChangeEntry = (e) => {
    const { name, value } = e.target
    const newData = { ...formData, [name]: value }
    
    // Calcular total automaticamente
    if (name === 'quantity' || name === 'unit_price') {
      const qty = parseFloat(newData.quantity) || 0
      const price = parseFloat(newData.unit_price) || 0
      newData.total_price = (qty * price).toFixed(2)
    }
    
    setFormData(newData)
  }

  const handleCreateEntry = async (e) => {
    e.preventDefault()
    try {
      const entryPayload = {
        entry_date: formData.entry_date,
        description: formData.description,
        entry_type: formData.entry_type,
        category_name: formData.category_name,
        quantity: formData.quantity ? parseFloat(formData.quantity) : null,
        unit_price: formData.unit_price ? parseFloat(formData.unit_price) : null,
        total_price: parseFloat(formData.total_price),
        payment_method: formData.payment_method || null,
        vendor_name: formData.vendor_name || null
      }
      
      await costEntriesService.create(projectId, entryPayload)
      
      setFormData({
        entry_date: new Date().toISOString().split('T')[0],
        entry_type: 'goods',
        description: '',
        quantity: '',
        unit_price: '',
        total_price: '',
        category_name: '',
        payment_method: 'pix',
        vendor_name: ''
      })
      setShowNewEntry(false)
      
      const entriesData = await costEntriesService.list(projectId)
      setCostEntries(entriesData)
    } catch (err) {
      setError('Erro ao criar lançamento')
    }
  }

  const handleDeleteEntry = async (entryId) => {
    if (window.confirm('Tem certeza que deseja deletar este lançamento?')) {
      try {
        await costEntriesService.delete(entryId)
        const entriesData = await costEntriesService.list(projectId)
        setCostEntries(entriesData)
      } catch (err) {
        setError('Erro ao deletar lançamento')
      }
    }
  }

  if (loading) return <div className="loading">Carregando...</div>
  if (error) return <div className="error">{error}</div>
  if (!project) return <div className="error">Projeto não encontrado</div>

  const formatDate = (dateStr) => {
    if (!dateStr) return '-'
    return new Date(dateStr).toLocaleDateString('pt-BR')
  }

  const formatCurrency = (value) => {
    if (!value) return '-'
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL'
    }).format(value)
  }

  const statusMap = {
    active: 'Ativo',
    paused: 'Pausado',
    finished: 'Concluído',
    archived: 'Arquivado'
  }

  const kindMap = {
    residential: 'Residencial',
    commercial: 'Comercial',
    reform: 'Reforma',
    other: 'Outro'
  }

  const totalCosts = costEntries.reduce((sum, entry) => sum + parseFloat(entry.total_price || 0), 0)

  return (
    <div className="project-details-container">
      <header className="project-header">
        <button onClick={() => navigate('/dashboard')} className="btn-back">
          ← Voltar
        </button>
        <h1>{project.name}</h1>
      </header>

      <main className="project-main">
        {/* SEÇÃO 1: Detalhes do Projeto */}
        <section className="project-info">
          <h2>Detalhes do Projeto</h2>
          <div className="info-grid">
            <div className="info-item">
              <label>Status:</label>
              <p>{statusMap[project.status] || project.status}</p>
            </div>
            <div className="info-item">
              <label>Tipo:</label>
              <p>{kindMap[project.kind] || project.kind}</p>
            </div>
            <div className="info-item">
              <label>Endereço:</label>
              <p>{project.address || '-'}</p>
            </div>
            <div className="info-item">
              <label>Data de Início:</label>
              <p>{formatDate(project.start_date)}</p>
            </div>
            <div className="info-item">
              <label>Data de Término:</label>
              <p>{formatDate(project.end_date)}</p>
            </div>
            <div className="info-item highlight">
              <label>Orçamento Total:</label>
              <p>{formatCurrency(project.budget_total)}</p>
            </div>
            <div className="info-item highlight">
              <label>Total Gasto:</label>
              <p>{formatCurrency(totalCosts)}</p>
            </div>
            {project.budget_total && (
              <div className="info-item highlight">
                <label>Saldo:</label>
                <p className={parseFloat(project.budget_total) - totalCosts >= 0 ? 'positive' : 'negative'}>
                  {formatCurrency(parseFloat(project.budget_total) - totalCosts)}
                </p>
              </div>
            )}
          </div>
          {project.notes && (
            <div className="notes">
              <label>Observações:</label>
              <p>{project.notes}</p>
            </div>
          )}
        </section>

        {/* SEÇÃO 2: Formulário de Novo Lançamento */}
        <section className="new-entry-section">
          <div className="section-header">
            <h2>Novo Lançamento</h2>
            {!showNewEntry && (
              <button
                onClick={() => setShowNewEntry(true)}
                className="btn-primary"
              >
                + Adicionar Item
              </button>
            )}
          </div>

          {showNewEntry && (
            <form onSubmit={handleCreateEntry} className="entry-form">
              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="entry_date">Data *</label>
                  <input
                    id="entry_date"
                    type="date"
                    name="entry_date"
                    value={formData.entry_date}
                    onChange={handleChangeEntry}
                    required
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="entry_type">Tipo *</label>
                  <select
                    id="entry_type"
                    name="entry_type"
                    value={formData.entry_type}
                    onChange={handleChangeEntry}
                    required
                  >
                    <option value="goods">Material</option>
                    <option value="service">Serviço</option>
                  </select>
                </div>

                <div className="form-group">
                  <label htmlFor="payment_method">Método de Pagamento</label>
                  <select
                    id="payment_method"
                    name="payment_method"
                    value={formData.payment_method}
                    onChange={handleChangeEntry}
                  >
                    <option value="pix">Pix</option>
                    <option value="dinheiro">Dinheiro</option>
                    <option value="debito">Débito</option>
                    <option value="credito">Crédito</option>
                    <option value="cheque">Cheque</option>
                    <option value="transferencia">Transferência</option>
                    <option value="boleto">Boleto</option>
                    <option value="outro">Outro</option>
                  </select>
                </div>
              </div>

              <div className="form-group full-width">
                <label htmlFor="description">Descrição *</label>
                <input
                  id="description"
                  type="text"
                  name="description"
                  value={formData.description}
                  onChange={handleChangeEntry}
                  placeholder="Ex: Cimento Portland 50kg"
                  required
                />
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="quantity">Quantidade</label>
                  <input
                    id="quantity"
                    type="number"
                    name="quantity"
                    value={formData.quantity}
                    onChange={handleChangeEntry}
                    placeholder="0"
                    step="0.01"
                  />
                </div>

                <div className="form-group">
                  <label htmlFor="unit_price">Preço Unitário</label>
                  <input
                    id="unit_price"
                    type="number"
                    name="unit_price"
                    value={formData.unit_price}
                    onChange={handleChangeEntry}
                    placeholder="0.00"
                    step="0.01"
                  />
                </div>

                <div className="form-group highlight-group">
                  <label htmlFor="total_price">Preço Total *</label>
                  <input
                    id="total_price"
                    type="number"
                    name="total_price"
                    value={formData.total_price}
                    onChange={handleChangeEntry}
                    placeholder="0.00"
                    step="0.01"
                    required
                  />
                </div>
              </div>

              <div className="form-row">
                <div className="form-group">
                  <label htmlFor="category_name">Categoria *</label>
                  <input
                    id="category_name"
                    type="text"
                    name="category_name"
                    value={formData.category_name}
                    onChange={handleChangeEntry}
                    placeholder="Ex: Material Elétrico"
                    required
                  />
                </div>

                <div className="form-group full-width">
                  <label htmlFor="vendor_name">Fornecedor</label>
                  <input
                    id="vendor_name"
                    type="text"
                    name="vendor_name"
                    value={formData.vendor_name}
                    onChange={handleChangeEntry}
                    placeholder="Ex: Loja de Materiais ABC"
                  />
                </div>
              </div>

              <div className="form-actions">
                <button type="submit" className="btn-primary">
                  Salvar Lançamento
                </button>
                <button
                  type="button"
                  onClick={() => setShowNewEntry(false)}
                  className="btn-secondary"
                >
                  Cancelar
                </button>
              </div>
            </form>
          )}
        </section>

        {/* SEÇÃO 3: Listagem de Custos */}
        <section className="entries-list-section">
          <h2>Lançamentos ({costEntries.length})</h2>
          {costEntries.length === 0 ? (
            <p className="empty-state">Nenhum lançamento registrado</p>
          ) : (
            <div className="entries-table">
              <div className="table-header">
                <div className="col-date">Data</div>
                <div className="col-type">Tipo</div>
                <div className="col-description">Descrição</div>
                <div className="col-quantity">Qtd</div>
                <div className="col-price">Preço Unit.</div>
                <div className="col-total">Total</div>
                <div className="col-category">Categoria</div>
                <div className="col-vendor">Fornecedor</div>
                <div className="col-method">Pagamento</div>
                <div className="col-actions">Ações</div>
              </div>
              {costEntries.map((entry) => (
                <div key={entry.id} className="table-row">
                  <div className="col-date">{formatDate(entry.entry_date)}</div>
                  <div className="col-type">
                    <span className={`badge badge-${entry.entry_type}`}>
                      {entry.entry_type === 'goods' ? 'Material' : 'Serviço'}
                    </span>
                  </div>
                  <div className="col-description">{entry.description}</div>
                  <div className="col-quantity">{entry.quantity || '-'}</div>
                  <div className="col-price">
                    {entry.unit_price ? formatCurrency(entry.unit_price) : '-'}
                  </div>
                  <div className="col-total">
                    {formatCurrency(entry.total_price)}
                  </div>
                  <div className="col-category">{entry.category_name || '-'}</div>
                  <div className="col-vendor">{entry.vendor_name || '-'}</div>
                  <div className="col-method">{entry.payment_method || '-'}</div>
                  <div className="col-actions">
                    <button
                      onClick={() => {
                        // TODO: implementar edição
                        console.log('Editar:', entry.id)
                      }}
                      className="btn-edit"
                      title="Editar"
                    >
                      ✏️
                    </button>
                    <button
                      onClick={() => handleDeleteEntry(entry.id)}
                      className="btn-delete"
                      title="Deletar"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              ))}
            </div>
          )}
          {costEntries.length > 0 && (
            <div className="total-row">
              <strong>Total de Custos:</strong>
              <strong>{formatCurrency(totalCosts)}</strong>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}