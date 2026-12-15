export const useApi = () => {
  const config = useRuntimeConfig()
  const apiBase = config.public.apiBase

  const createRun = async (file) => {
    const formData = new FormData()
    formData.append('file', file)

    const response = await fetch(`${apiBase}/api/runs`, {
      method: 'POST',
      body: formData
    })

    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail?.message || error.detail || 'Upload failed')
    }

    return await response.json()
  }

  const solveRun = async (runId, solveRequest) => {
    const response = await fetch(`${apiBase}/api/runs/${runId}/solve`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify(solveRequest)
    })

    if (!response.ok) {
      const error = await response.json()
      throw new Error(error.detail || 'Solve failed')
    }

    return await response.json()
  }

  const getDownloadUrl = (runId) => {
    return `${apiBase}/api/runs/${runId}/download`
  }

  return {
    createRun,
    solveRun,
    getDownloadUrl
  }
}
