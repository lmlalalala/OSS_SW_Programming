const assert = require('node:assert');
const { toCamelCase, removeDuplicates } = require('./index');

assert.strictEqual(
    toCamelCase('hello world'),
    'helloWorld'
);

assert.deepStrictEqual(
    removeDuplicates([1, 2, 2, 3]),
    [1, 2, 3]
);

console.log('All tests passed!');
