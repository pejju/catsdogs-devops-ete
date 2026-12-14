// "Build" step for a plain Node.js app: make sure every module loads
// and the Express app can be created without errors.
const { createApp } = require('../src/app');
createApp();
console.log('Build check passed: application modules load successfully');
