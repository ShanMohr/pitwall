import { create } from 'zustand'

export type Experience = 'beginner' | 'advanced'

const STORAGE_KEY = 'pitwall.experience'

function load(): Experience {
  try {
    return localStorage.getItem(STORAGE_KEY) === 'advanced' ? 'advanced' : 'beginner'
  } catch {
    return 'beginner' // storage can be unavailable (privacy modes, sandboxed frames)
  }
}

interface Preferences {
  experience: Experience
  setExperience: (e: Experience) => void
}

export const usePreferences = create<Preferences>((set) => ({
  experience: load(),
  setExperience: (experience) => {
    try {
      localStorage.setItem(STORAGE_KEY, experience)
    } catch {
      /* preference still applies for this visit */
    }
    set({ experience })
  },
}))
