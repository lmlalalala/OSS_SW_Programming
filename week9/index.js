const { camelCase, uniq } = require('lodash');

function toCamelCase(text) {
    return camelCase(text);
}

function removeDuplicates(items) {
    return uniq(items);
}

module.exports = {
    toCamelCase,
    removeDuplicates
};
