function add(a, b) {
  return a + b;
}

function divide(a, b) {
  if (b === 0) {
    throw new Error('Cannot divide by zero');
  }

  return a / b;
}

function isValidEmail(email) {
  if (typeof email !== 'string') {
    return false;
  }

  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

module.exports = { add, divide, isValidEmail };

function calculateAverage(numbers) {
  if (numbers.length === 0) {
    return 0;
  }

  const sum = numbers.reduce((total, number) => total + number, 0);

  return sum / numbers.length;
}

module.exports.calculateAverage = calculateAverage;

function removeDuplicates(items) {
  const result = [];

  for (const item of items) {
    if (!result.includes(item)) {
      result.push(item);
    }
  }

  return result;
}

module.exports.removeDuplicates = removeDuplicates;
