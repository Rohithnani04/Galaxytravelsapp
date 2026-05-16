import { Link } from 'react-router-dom';
import { Button } from '../components/common';
import { Rocket, Earth, Security, Flash } from '@carbon/icons-react';

export const Home = () => {
  const features = [
    {
      icon: <Rocket size={32} />,
      title: 'Global Travel',
      description: 'Explore destinations worldwide with our modern aircraft fleet.',
    },
    {
      icon: <Earth size={32} />,
      title: 'Multiple Destinations',
      description: 'From major cities to exotic locations, discover new places and book your journey today.',
    },
    {
      icon: <Security size={32} />,
      title: 'Safe & Secure',
      description: 'Your safety is our priority with advanced navigation and security systems.',
    },
    {
      icon: <Flash size={32} />,
      title: 'Instant Booking',
      description: 'Book your flight in seconds and receive instant confirmation.',
    },
  ];

  return (
    <div className="space-y-20">
      {/* Hero Section */}
      <section className="text-center py-20">
        <div>
          <h1 className="text-5xl md:text-7xl font-bold mb-6">
            <span style={{ color: 'var(--cds-button-primary)' }}>
              Journey Beyond
            </span>
            <br />
            <span style={{ color: 'var(--cds-text-primary)' }}>Your Expectations</span>
          </h1>
        </div>

        <p 
          className="text-xl mb-8 max-w-2xl mx-auto"
          style={{ color: 'var(--cds-text-secondary)' }}
        >
          Experience the future of travel with Galaxium. Book your
          flight and explore the wonders of the world.
        </p>

        <div className="flex flex-col sm:flex-row gap-4 justify-center">
          <Link to="/flights">
            <Button size="lg" className="w-full sm:w-auto">
              Explore Flights
            </Button>
          </Link>
          <Button variant="secondary" size="lg" className="w-full sm:w-auto">
            Learn More
          </Button>
        </div>
      </section>

      {/* Features Section */}
      <section>
        <h2 
          className="text-3xl md:text-4xl font-bold text-center mb-12"
          style={{ color: 'var(--cds-text-primary)' }}
        >
          Why Choose Galaxium?
        </h2>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          {features.map((feature, index) => (
            <div
              key={index}
              className="p-6 text-center rounded transition-all duration-300"
              style={{ 
                backgroundColor: 'var(--cds-layer-01)',
                border: `1px solid var(--cds-border-subtle-01)`
              }}
            >
              <div 
                className="inline-flex items-center justify-center w-16 h-16 rounded-full mb-4"
                style={{ backgroundColor: 'var(--cds-button-primary)' }}
              >
                <div style={{ color: 'white' }}>{feature.icon}</div>
              </div>
              <h3 
                className="text-xl font-semibold mb-2"
                style={{ color: 'var(--cds-text-primary)' }}
              >
                {feature.title}
              </h3>
              <p style={{ color: 'var(--cds-text-secondary)' }}>{feature.description}</p>
            </div>
          ))}
        </div>
      </section>

      {/* CTA Section */}
      <section 
        className="p-12 text-center rounded"
        style={{ 
          backgroundColor: 'var(--cds-button-primary)',
          color: 'white'
        }}
      >
        <h2 className="text-3xl md:text-4xl font-bold mb-4">
          Ready for Your Adventure?
        </h2>
        <p className="text-lg mb-8 max-w-2xl mx-auto" style={{ opacity: 0.9 }}>
          Join thousands of travelers who have already booked their
          journey. Your adventure awaits!
        </p>
        <Link to="/flights">
          <Button variant="secondary" size="lg">
            Book Your Flight Now
          </Button>
        </Link>
      </section>
    </div>
  );
};

// Made with Bob
