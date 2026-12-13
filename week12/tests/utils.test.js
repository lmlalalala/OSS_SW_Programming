const { add, divide, isValidEmail, calculateAverage, removeDuplicates } = require('../src/utils');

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

describe('calculateAverage', () => {
  test('calculates the average of numbers', () => {
    expect(calculateAverage([10, 20, 30])).toBe(20);
  });

  test('calculates the average of one number', () => {
    expect(calculateAverage([5])).toBe(5);
  });

  test('returns zero for an empty array', () => {
    expect(calculateAverage([])).toBe(0);
  });

  test('calculates a decimal average', () => {
    expect(calculateAverage([1, 2])).toBe(1.5);
  });
});

describe('removeDuplicates', () => {
  test('removes duplicate numbers', () => {
    expect(removeDuplicates([1, 1, 2, 3, 3])).toEqual([1, 2, 3]);
  });

  test('keeps unique values', () => {
    expect(removeDuplicates([1, 2, 3])).toEqual([1, 2, 3]);
  });

  test('handles an empty array', () => {
    expect(removeDuplicates([])).toEqual([]);
  });

  test('removes duplicate strings', () => {
    expect(removeDuplicates(['a', 'b', 'a'])).toEqual(['a', 'b']);
  });
});
