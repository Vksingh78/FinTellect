import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.fintellect.app',
  appName: 'FinTellect',
  webDir: 'dist',
  server: {
    androidScheme: 'http', // Ye line zaroori hai
    cleartext: true        // Ye bhi zaroori hai
  }
};

export default config;