const { add } = require('../src/utils');

describe('add', () => {
  test.each([
    [2, 3, 5],
    [-2, -3, -5],
    [5, 0, 5]
  ])('add(%i, %i) returns %i', (a, b, expected) => {
    expect(add(a, b)).toBe(expected);
  });
});
