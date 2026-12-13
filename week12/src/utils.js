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

  let sum = 0;

  for (const number of numbers) {
    sum += number;
  }

  return sum / numbers.length;
}

module.exports.calculateAverage = calculateAverage;
