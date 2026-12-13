const { add, divide, isValidEmail } = require('../src/utils');

describe('add', () => {
  test.each([
    [2, 3, 5],
    [-2, -3, -5],
    [5, 0, 5]
  ])('add(%i, %i) returns %i', (a, b, expected) => {
    expect(add(a, b)).toBe(expected);
  });
});

describe('divide', () => {
  test('divides two numbers', () => {
    expect(divide(10, 2)).toBe(5);
  });

  test('returns a decimal result', () => {
    expect(divide(5, 2)).toBe(2.5);
  });

  test('throws an error when dividing by zero', () => {
    expect(() => divide(10, 0)).toThrow('Cannot divide by zero');
  });
});

describe('isValidEmail', () => {
  test.each([
    ['user@example.com', true],
    ['user.name@example.com', true],
    ['userexample.com', false],
    ['user@', false],
    ['', false],
    [null, false],
    ['user @example.com', false]
  ])('validates email %s as %s', (email, expected) => {
    expect(isValidEmail(email)).toBe(expected);
  });
});
