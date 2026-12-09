/**
 * Unidades do Residencial Mirante (projeto demonstrativo): 13 andares-tipo,
 * 4 apartamentos por andar. Situação fictícia, fixa por andar, para mostrar
 * a escolha de unidade. Sem Three.js, para a página importar sem peso.
 */
export type UnitStatus = 'disponivel' | 'reservado' | 'vendido'

export type Unit = {
  number: string
  bedrooms: number
  area: number
  status: UnitStatus
}

export const PREDIO_FLOORS = 13

const TYPES = [
  { bedrooms: 3, area: 94 },
  { bedrooms: 2, area: 72 },
  { bedrooms: 2, area: 72 },
  { bedrooms: 3, area: 94 },
]

/** situação estável por andar e unidade: andares baixos mais vendidos */
function statusFor(floor: number, i: number): UnitStatus {
  const h = ((floor * 7 + i * 13 + floor * i * 3) % 10) / 10
  const sold = 0.62 - floor * 0.035
  if (h < sold) return 'vendido'
  if (h < sold + 0.15) return 'reservado'
  return 'disponivel'
}

export function unitsOf(floor: number): Unit[] {
  return TYPES.map((t, i) => ({
    number: `${floor}${String(i + 1).padStart(2, '0')}`,
    ...t,
    status: statusFor(floor, i),
  }))
}
