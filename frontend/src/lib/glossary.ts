import type { SessionKind } from '../api/types'

/** Plain-language explanations shown in beginner mode. */
export const GLOSSARY = {
  pos: 'Finishing or classification position.',
  grid: 'Where the driver started the race. Penalties can move drivers from their qualifying position.',
  q: 'Qualifying has three knockout stages. The slowest drivers drop out after Q1 and Q2, and the fastest ten fight for pole in Q3.',
  sq: 'Sprint qualifying sets the grid for the Saturday sprint, with the same three-stage knockout format as qualifying.',
  bestLap: "The driver's fastest single lap in the session.",
  gap: 'How far behind the fastest lap of the session.',
  laps: 'Laps completed.',
  raceTime: "The winner's total race time. For everyone else, how far they finished behind the winner.",
  status: 'Whether the driver finished, was lapped (+1 Lap) or retired, with the reason when published.',
  points: 'Championship points scored.',
  practice:
    'Practice sessions let teams test set-ups and tyres. Times are useful clues but not a ranking: teams run different fuel loads and programmes.',
} as const

export function sessionIntro(kind: SessionKind): string {
  switch (kind) {
    case 'practice':
      return GLOSSARY.practice
    case 'qualifying':
      return GLOSSARY.q
    case 'sprint_qualifying':
      return GLOSSARY.sq
    case 'sprint':
      return 'A short race of about 100 km on Saturday, with points for the top eight.'
    case 'race':
      return 'The Grand Prix itself. Points go to the top ten finishers.'
    default:
      return ''
  }
}
