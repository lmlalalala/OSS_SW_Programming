module.exports = {
  rootDir: '..',
  testEnvironment: 'node',
  coverageProvider: 'v8',
  testMatch: ['<rootDir>/week12/tests/**/*.test.js'],
  collectCoverageFrom: [
    'week12/src/**/*.js',
    'week9/index.js'
  ],
  coverageDirectory: '<rootDir>/week12/coverage',
  coverageThreshold: {
    global: {
      branches: 80,
      functions: 80,
      lines: 80,
      statements: 80
    }
  }
};
