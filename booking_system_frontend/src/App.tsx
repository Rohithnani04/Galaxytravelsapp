import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { Theme } from '@carbon/react';
import { UserProvider } from './hooks/useUser';
import { ThemeProvider, useTheme } from './hooks/useTheme';
import { Layout } from './components/layout/Layout';
import { Home } from './pages/Home';
import { Flights } from './pages/Flights';
import { MyBookings } from './pages/MyBookings';

function AppContent() {
  const { theme } = useTheme();
  
  return (
    <Theme theme={theme}>
      <BrowserRouter>
        <UserProvider>
          <Layout>
            <Routes>
              <Route path="/" element={<Home />} />
              <Route path="/flights" element={<Flights />} />
              <Route path="/bookings" element={<MyBookings />} />
              <Route path="*" element={<Home />} />
            </Routes>
          </Layout>
        </UserProvider>
      </BrowserRouter>
    </Theme>
  );
}

function App() {
  return (
    <ThemeProvider>
      <AppContent />
    </ThemeProvider>
  );
}

export default App;

// Made with Bob
