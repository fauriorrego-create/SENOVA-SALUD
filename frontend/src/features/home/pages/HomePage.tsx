import { Box } from '@mui/material';
import { HeroSection } from '../components/HeroSection';
import { ModulesShowcaseSection } from '../components/ModulesShowcaseSection';
import { HowItWorksSection } from '../components/HowItWorksSection';
import { TechnologySection } from '../components/TechnologySection';
import { SecurityPrivacySection } from '../components/SecurityPrivacySection';
import { FinalCtaSection } from '../components/FinalCtaSection';

export function HomePage() {
  return (
    <Box>
      <HeroSection />
      <ModulesShowcaseSection />
      <HowItWorksSection />
      <TechnologySection />
      <SecurityPrivacySection />
      <FinalCtaSection />
    </Box>
  );
}
