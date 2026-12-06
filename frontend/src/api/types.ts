/** Friendly aliases over the generated OpenAPI types (`npm run gen:api`). */
import type { components } from './schema'

type S = components['schemas']

export type Meta = S['Meta']
export type Season = S['Season']
export type EventSummary = S['EventSummary']
export type SessionSummary = S['SessionSummary']
export type SessionKind = S['SessionKind']
export type SessionResults = S['SessionResults']
export type DriverResult = S['DriverResult']
export type Health = S['Health']

export interface Envelope<T> {
  data: T
  meta: Meta
}
