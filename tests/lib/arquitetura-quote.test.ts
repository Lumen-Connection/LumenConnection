import { test, describe } from 'node:test'
import assert from 'node:assert/strict'
import { buildArchQuoteMessage } from '../../src/lib/arquitetura-quote.ts'
import { buildMailtoUrl, buildWhatsAppUrl, CONTACT } from '../../src/lib/contact.ts'

describe('buildArchQuoteMessage', () => {
  test('lists the filled fields in order and skips empty ones', () => {
    const msg = buildArchQuoteMessage({
      name: '  Ana  Souza ',
      projectType: 'Prédio residencial',
      size: '12 andares',
      services: ['Renders', 'Site 3D interativo'],
      deadline: '',
    })
    assert.equal(
      msg,
      'Olá, Lumen! Quero um orçamento de modelagem 3D.\n\nNome: Ana Souza\nTipo de obra: Prédio residencial\nMetragem: 12 andares\nServiços: Renders, Site 3D interativo',
    )
  })

  test('uses English labels for en', () => {
    const msg = buildArchQuoteMessage({ name: 'Ana', projectType: 'House', services: [] }, 'en')
    assert.ok(msg.startsWith('Hi, Lumen!'))
    assert.ok(msg.includes('Project type: House'))
  })

  test('keeps notes on their own paragraph and caps long input', () => {
    const msg = buildArchQuoteMessage({ name: 'x'.repeat(500), projectType: 'Casa', services: [], notes: 'Tenho a planta em PDF.' })
    assert.ok(msg.includes(`Nome: ${'x'.repeat(80)}\n`))
    assert.ok(msg.endsWith('\n\nDetalhes: Tenho a planta em PDF.'))
  })

  test('survives the WhatsApp URL round trip', () => {
    const msg = buildArchQuoteMessage({ name: 'Zé & Cia', projectType: 'Galpão #2', services: ['Vídeo'] })
    assert.equal(new URL(buildWhatsAppUrl(msg)).searchParams.get('text'), msg)
  })
})

describe('buildMailtoUrl with body', () => {
  test('adds subject and body', () => {
    const url = buildMailtoUrl('Orçamento 3D', 'Linha 1\nLinha 2')
    assert.ok(url.startsWith(`mailto:${CONTACT.email}?subject=Or%C3%A7amento%203D&body=`))
    assert.ok(url.includes('Linha%201%0ALinha%202'))
  })

  test('body alone still works', () => {
    assert.equal(buildMailtoUrl(undefined, 'oi'), `mailto:${CONTACT.email}?body=oi`)
  })
})
