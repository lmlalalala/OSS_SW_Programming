const _ = require('lodash');

function toCamelCase(text) {
    return _.camelCase(text);
}

function removeDuplicates(items) {
    return _.uniq(items);
}

module.exports = {
    toCamelCase,
    removeDuplicates
};
