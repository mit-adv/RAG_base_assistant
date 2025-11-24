import { z } from 'zod'

export const ExampleSchema = z.object({
  text: z.string().min(1)
})

export type Example = z.infer<typeof ExampleSchema>
