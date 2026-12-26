import assert from 'node:assert/strict'
import test from 'node:test'
import { findMistake, isUnusual } from './checkStock.js'

test('whole numbers and an empty box are fine', () => {
  for (const typed of ['', '0', '6', ' 25 ']) assert.equal(findMistake(typed), null)
})

test('letters, minus and half kg get a message', () => {
  assert.equal(findMistake('6o'), 'Use numbers only, like 6.')
  assert.equal(findMistake('-3'), 'Use numbers only, like 6.')
  assert.equal(findMistake('2.5'), 'Use whole kg, like 3.')
})

test('stock for 3 days or more gets a warning', () => {
  // 20 kg a day, so the warning starts at 60 kg
  assert.equal(isUnusual('59', 20), false)
  assert.equal(isUnusual('60', 20), true)
  assert.equal(isUnusual('0', 0), false)
})
