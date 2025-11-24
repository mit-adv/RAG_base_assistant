import api from '../../lib/axios'

export async function fetchExample() {
  const res = await api.get('/api/example')
  return res.data
}
