import { useState } from 'react'

export function useExample(initial = '') {
  const [value, setValue] = useState(initial)
  return { value, setValue }
}
