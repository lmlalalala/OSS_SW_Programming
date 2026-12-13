const {
  toCamelCase,
  removeDuplicates
} = require('../../week9/index');

describe('Legacy: toCamelCase', () => {
  test.each([
    ['hello world', 'helloWorld'],
    ['HELLO WORLD', 'helloWorld'],
    ['hello-world', 'helloWorld'],
    ['hello_world', 'helloWorld'],
    ['alreadyCamelCase', 'alreadyCamelCase'],
    ['', ''],
    [null, '']
  ])('converts %s to %s', (input, expected) => {
    expect(toCamelCase(input)).toBe(expected);
  });
});

describe('Legacy: removeDuplicates', () => {
  test.each([
    [[1, 2, 2, 3], [1, 2, 3]],
    [[1, 2, 3], [1, 2, 3]],
    [[1, 1, 1], [1]],
    [[], []],
    [['a', 'b', 'a'], ['a', 'b']],
    [[3, 1, 3, 2], [3, 1, 2]],
    [[1, '1', 1], [1, '1']]
  ])('removes duplicates from %j', (input, expected) => {
    expect(removeDuplicates(input)).toEqual(expected);
  });
});
