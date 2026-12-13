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

  if (/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
    return true;
  }

  return false;
}

module.exports = { add, divide, isValidEmail };
