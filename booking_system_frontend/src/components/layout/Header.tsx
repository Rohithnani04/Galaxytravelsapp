import { Link, useLocation } from 'react-router-dom';
import { 
  Header as CarbonHeader, 
  HeaderName, 
  HeaderNavigation, 
  HeaderMenuItem, 
  HeaderGlobalBar, 
  HeaderGlobalAction 
} from '@carbon/react';
import { Plane, Asleep, Light, Logout, User } from '@carbon/icons-react';
import { useTheme } from '../../hooks/useTheme';
import { useUser } from '../../hooks/useUser';

export const Header = () => {
  const location = useLocation();
  const { theme, toggleTheme } = useTheme();
  const { user, logout } = useUser();

  const isActive = (path: string) => location.pathname === path;

  return (
    <CarbonHeader aria-label="Galaxium Travels">
      <HeaderName as={Link} to="/" prefix="">
        <Plane size={20} style={{ marginRight: '8px' }} />
        Galaxium Travels
      </HeaderName>
      
      <HeaderNavigation aria-label="Main navigation">
        <HeaderMenuItem 
          as={Link} 
          to="/"
          isActive={isActive('/')}
        >
          Home
        </HeaderMenuItem>
        <HeaderMenuItem 
          as={Link} 
          to="/flights"
          isActive={isActive('/flights')}
        >
          Flights
        </HeaderMenuItem>
        {user && (
          <HeaderMenuItem 
            as={Link} 
            to="/bookings"
            isActive={isActive('/bookings')}
          >
            My Bookings
          </HeaderMenuItem>
        )}
      </HeaderNavigation>
      
      <HeaderGlobalBar>
        <HeaderGlobalAction
          aria-label="Toggle theme"
          onClick={toggleTheme}
          tooltipAlignment="end"
        >
          {theme === 'g100' ? <Light size={20} /> : <Asleep size={20} />}
        </HeaderGlobalAction>
        
        {user && (
          <>
            <HeaderGlobalAction
              aria-label={`User: ${user.name}`}
              tooltipAlignment="end"
            >
              <User size={20} />
            </HeaderGlobalAction>
            <HeaderGlobalAction
              aria-label="Logout"
              onClick={logout}
              tooltipAlignment="end"
            >
              <Logout size={20} />
            </HeaderGlobalAction>
          </>
        )}
      </HeaderGlobalBar>
    </CarbonHeader>
  );
};

// Made with Bob
