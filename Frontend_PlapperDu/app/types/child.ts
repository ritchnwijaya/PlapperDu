export type ChildProfile = {
  id: number
  name: string
  birthdate?: string | null
  age_in_months?: number | null
  languages?: string
  main_language?: string | null
  avatar?: string | null
  language_phase?: string | null
  relationship?: string | null
  isActive: boolean
  family_id?: number | null
}

export type ShareCode = {
  code: string
  expires_at?: string | null
}
