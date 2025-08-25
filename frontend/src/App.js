import React, { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate, useNavigate } from 'react-router-dom';
import axios from 'axios';
import { Button } from './components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './components/ui/card';
import { Input } from './components/ui/input';
import { Label } from './components/ui/label';
import { Textarea } from './components/ui/textarea';
import { Badge } from './components/ui/badge';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './components/ui/select';
import { Checkbox } from './components/ui/checkbox';
import { MapPin, Briefcase, Clock, Heart, Star, Building, Phone, Mail, User, ChevronRight, Eye, Bookmark, BookmarkCheck, History } from 'lucide-react';
import './App.css';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Language Context
const LanguageContext = React.createContext();

// Translation dictionaries
const translations = {
  fr: {
    // Common
    email: 'Email',
    password: 'Mot de passe',
    loading: 'Chargement...',
    back: '← Retour',
    login: 'Se connecter',
    register: 'Créer mon compte',
    alreadyHaveAccount: 'J\'ai déjà un compte ?',
    createNewAccount: 'Créer un nouveau compte',
    loginHere: 'Se connecter ici',
    
    // Landing Page
    welcomeTitle: 'Bienvenue sur Job Cité',
    platformSubtitle: 'La plateforme d\'emploi #1 à Montréal',
    montreal: 'Montréal',
    jobSeekerTitle: 'Je cherche un emploi',
    jobSeekerDesc: 'Trouvez des opportunités d\'emploi d\'entrée à Montréal',
    employerTitle: 'Je recrute',
    employerDesc: 'Trouvez des candidats motivés pour des postes d\'entrée',
    speciallyForYou: '✨ Spécialement pour vous :',
    forYourCompany: '🎯 Pour votre entreprise :',
    startSearch: 'Commencer ma recherche',
    publishJobs: 'Publier mes offres',
    alreadyAccount: 'Déjà un compte ?',
    
    // Job Seeker Benefits
    entryJobs: 'Postes d\'entrée sans expérience requise',
    softSkills: 'Mettez en avant vos qualités personnelles',
    nearbyJobs: 'Emplois près de chez vous',
    quickApplication: 'Candidature rapide en un clic',
    
    // Employer Benefits
    motivatedCandidates: 'Jeunes candidats motivés et fiables',
    simplePosting: 'Publication d\'offres simple et rapide',
    skillsEvaluation: 'Évaluation basée sur les qualités personnelles',
    directContact: 'Contact direct avec les candidats',
    
    // Stats
    companies: '+50 entreprises partenaires',
    jobs: '+200 emplois postés',
    youth: '+500 jeunes inscrits',
    
    // Forms
    jobSeekerAccount: 'Compte Chercheur d\'emploi',
    findFirstJob: 'Trouvez votre premier emploi à Montréal',
    employerAccount: 'Compte Employeur',
    recruitMotivated: 'Recrutez des candidats motivés',
    connection: 'Connexion',
    connectToAccount: 'Connectez-vous à votre compte Job Cité',
    
    // Profile Form
    createProfile: 'Créez votre profil',
    profileDescription: 'Dites-nous en plus sur vous pour que les employeurs puissent vous découvrir',
    firstName: 'Prénom',
    lastName: 'Nom',
    phone: 'Téléphone',
    neighborhoods: 'Quartiers où vous souhaitez travailler',
    yourSoftSkills: 'Vos qualités personnelles',
    motivation: 'Pourquoi voulez-vous travailler? (Optionnel)',
    motivationPlaceholder: 'Parlez de votre motivation, vos objectifs...',
    availability: 'Jours de disponibilité',
    preferredHours: 'Horaires préférés',
    createMyProfile: 'Créer mon profil',
    
    // Availability
    monday: 'Lundi',
    tuesday: 'Mardi',
    wednesday: 'Mercredi',
    thursday: 'Jeudi',
    friday: 'Vendredi',
    saturday: 'Samedi',
    sunday: 'Dimanche',
    morning: 'Matin (8h-12h)',
    afternoon: 'Après-midi (12h-17h)',
    evening: 'Soir (17h-22h)',
    flexible: 'Flexible',
    
    // Work Time Preferences
    workTimePreference: 'Temps de travail désiré',
    fullTime: 'Temps plein (35-40h/semaine)',
    partTime: 'Temps partiel (moins de 30h/semaine)',
    casual: 'Occasionnel/Sur appel',
    weekend: 'Fins de semaine seulement',
    evenings: 'Soirs seulement',
    student: 'Horaire étudiant (15-25h/semaine)',
    summer: 'Emploi d\'été seulement',
    flexibleHours: 'Horaires flexibles',
    
    // Start Date Availability
    startDateAvailability: 'Prêt à débuter le travail quand',
    immediately: 'Immédiatement',
    oneWeek: 'Dans 1 semaine',
    twoWeeks: 'Dans 2 semaines',
    oneMonth: 'Dans 1 mois',
    afterSchool: 'Après la fin des cours/session',
    specificDate: 'À une date précise',
    flexible: 'Flexible',
    
    // Dashboard
    hello: 'Bonjour',
    discoverOpportunities: 'Découvrez les opportunités d\'emploi près de chez vous',
    myAccount: 'Mon Compte',
    logout: 'Déconnexion',
    filterJobs: 'Filtrer les emplois',
    neighborhood: 'Quartier',
    allNeighborhoods: 'Tous les quartiers',
    jobType: 'Type d\'emploi',
    allTypes: 'Tous les types',
    apply: 'Postuler',
    published: 'Publié',
    
    // Employer Dashboard
    employerDashboard: 'Tableau de bord',
    manageOffers: 'Gérez vos offres d\'emploi et candidatures',
    
    // Company Profile
    companyProfile: 'Profil entreprise',
    createCompanyProfile: 'Créez le profil de votre entreprise pour publier des offres d\'emploi',
    companyName: 'Nom de l\'entreprise',
    contactPerson: 'Personne de contact',
    address: 'Adresse',
    companyDescription: 'Description de l\'entreprise',
    companyDescPlaceholder: 'Décrivez votre entreprise, vos valeurs, votre environnement de travail...',
    companyDescriptionHelper: 'Décrivez bien votre entreprise pour vous distinguer des autres. Les postulants verront votre description lors de leur candidature.',
    createCompanyProfile2: 'Créer le profil entreprise',
    
    // Other Neighborhood
    otherNeighborhood: 'Autre quartier',
    specifyOtherNeighborhood: 'Précisez votre quartier',
    otherNeighborhoodPlaceholder: 'Ex: Rosemont-La Petite-Patrie, Côte-Saint-Luc...',
    
    // Geolocation
    detectLocation: 'Détecter ma position',
    detecting: 'Détection...',
    locationDetected: 'Quartier détecté',
    locationError: 'Erreur de géolocalisation',
    manualSelection: 'Vous pouvez sélectionner manuellement votre quartier ci-dessous.',
    
    // Experiences
    myExperiences: 'Mes expériences',
    experiencesDescription: 'Parlez-nous de vos expériences (école, sport, bénévolat, projets, etc.)',
    addExperience: 'Ajouter une expérience',
    experienceTitle: 'Titre de l\'expérience',
    experienceTitlePlaceholder: 'Ex: Capitaine équipe de soccer, Projet scolaire, Bénévolat...',
    experienceType: 'Type d\'expérience',
    experienceDescription: 'Description',
    experienceDescriptionPlaceholder: 'Décrivez ce que vous avez appris, accompli, les défis relevés...',
    experienceTime: 'Période (optionnel)',
    experienceTimePlaceholder: 'Ex: 2023-2024, Été 2023, 6 mois...',
    removeExperience: 'Supprimer',
    school: 'École/Études',
    sports: 'Sport/Activité physique',
    volunteer: 'Bénévolat',
    personal: 'Projet personnel',
    community: 'Activité communautaire',
    family: 'Responsabilité familiale',
    other: 'Autre'
  },
  en: {
    // Common
    email: 'Email',
    password: 'Password',
    loading: 'Loading...',
    back: '← Back',
    login: 'Sign In',
    register: 'Create Account',
    alreadyHaveAccount: 'Already have an account?',
    createNewAccount: 'Create New Account',
    loginHere: 'Sign in here',
    
    // Landing Page
    welcomeTitle: 'Welcome to Job Cité',
    platformSubtitle: 'Montreal\'s #1 Job Platform',
    montreal: 'Montreal',
    jobSeekerTitle: 'I\'m looking for a job',
    jobSeekerDesc: 'Find entry-level job opportunities in Montreal',
    employerTitle: 'I\'m hiring',
    employerDesc: 'Find motivated candidates for entry-level positions',
    speciallyForYou: '✨ Especially for you:',
    forYourCompany: '🎯 For your business:',
    startSearch: 'Start my search',
    publishJobs: 'Post my jobs',
    alreadyAccount: 'Already have an account?',
    
    // Job Seeker Benefits
    entryJobs: 'Entry-level positions, no experience required',
    softSkills: 'Highlight your soft skills',
    nearbyJobs: 'Jobs near you',
    quickApplication: 'Quick one-click application',
    
    // Employer Benefits
    motivatedCandidates: 'Young, motivated and reliable candidates',
    simplePosting: 'Simple and fast job posting',
    skillsEvaluation: 'Soft skills-based evaluation',
    directContact: 'Direct contact with candidates',
    
    // Stats
    companies: '+50 partner companies',
    jobs: '+200 jobs posted',
    youth: '+500 registered youth',
    
    // Forms
    jobSeekerAccount: 'Job Seeker Account',
    findFirstJob: 'Find your first job in Montreal',
    employerAccount: 'Employer Account',
    recruitMotivated: 'Recruit motivated candidates',
    connection: 'Sign In',
    connectToAccount: 'Sign in to your Job Cité account',
    
    // Profile Form
    createProfile: 'Create your profile',
    profileDescription: 'Tell us more about yourself so employers can discover you',
    firstName: 'First Name',
    lastName: 'Last Name',
    phone: 'Phone',
    neighborhoods: 'Areas where you want to work',
    yourSoftSkills: 'Your soft skills',
    motivation: 'Why do you want to work? (Optional)',
    motivationPlaceholder: 'Tell us about your motivation, your goals...',
    availability: 'Days of availability',
    preferredHours: 'Preferred hours',
    createMyProfile: 'Create my profile',
    
    // Availability
    monday: 'Monday',
    tuesday: 'Tuesday',
    wednesday: 'Wednesday',
    thursday: 'Thursday',
    friday: 'Friday',
    saturday: 'Saturday',
    sunday: 'Sunday',
    morning: 'Morning (8AM-12PM)',
    afternoon: 'Afternoon (12PM-5PM)',
    evening: 'Evening (5PM-10PM)',
    flexible: 'Flexible',
    
    // Work Time Preferences
    workTimePreference: 'Desired work time',
    fullTime: 'Full-time (35-40h/week)',
    partTime: 'Part-time (less than 30h/week)',
    casual: 'Casual/On-call',
    weekend: 'Weekends only',
    evenings: 'Evenings only',
    student: 'Student schedule (15-25h/week)',
    summer: 'Summer job only',
    flexibleHours: 'Flexible hours',
    
    // Start Date Availability
    startDateAvailability: 'Ready to start work when',
    immediately: 'Immediately',
    oneWeek: 'In 1 week',
    twoWeeks: 'In 2 weeks',
    oneMonth: 'In 1 month',
    afterSchool: 'After school/session ends',
    specificDate: 'On a specific date',
    flexible: 'Flexible',
    
    // Dashboard
    hello: 'Hello',
    discoverOpportunities: 'Discover job opportunities near you',
    myAccount: 'My Account',
    logout: 'Logout',
    filterJobs: 'Filter jobs',
    neighborhood: 'Area',
    allNeighborhoods: 'All areas',
    jobType: 'Job type',
    allTypes: 'All types',
    apply: 'Apply',
    published: 'Published',
    
    // Employer Dashboard
    employerDashboard: 'Dashboard',
    manageOffers: 'Manage your job postings and applications',
    
    // Company Profile
    companyProfile: 'Company Profile',
    createCompanyProfile: 'Create your company profile to post job offers',
    companyName: 'Company Name',
    contactPerson: 'Contact Person',
    address: 'Address',
    companyDescription: 'Company Description',
    companyDescPlaceholder: 'Describe your company, your values, work environment...',
    createCompanyProfile2: 'Create company profile',
    
    // Other Neighborhood
    otherNeighborhood: 'Other area',
    specifyOtherNeighborhood: 'Specify your area',
    otherNeighborhoodPlaceholder: 'Ex: Rosemont-La Petite-Patrie, Côte-Saint-Luc...',
    
    // Geolocation
    detectLocation: 'Detect my location',
    detecting: 'Detecting...',
    locationDetected: 'Detected area',
    locationError: 'Geolocation error',
    manualSelection: 'You can manually select your area below.',
    
    // Experiences
    myExperiences: 'My experiences',
    experiencesDescription: 'Tell us about your experiences (school, sports, volunteer work, projects, etc.)',
    addExperience: 'Add experience',
    experienceTitle: 'Experience title',
    experienceTitlePlaceholder: 'Ex: Team captain, School project, Volunteer work...',
    experienceType: 'Experience type',
    experienceDescription: 'Description',
    experienceDescriptionPlaceholder: 'Describe what you learned, accomplished, challenges you overcame...',
    experienceTime: 'Time period (optional)',
    experienceTimePlaceholder: 'Ex: 2023-2024, Summer 2023, 6 months...',
    removeExperience: 'Remove',
    school: 'School/Studies',
    sports: 'Sports/Physical activity',
    volunteer: 'Volunteer work',
    personal: 'Personal project',
    community: 'Community activity',
    family: 'Family responsibility',
    other: 'Other'
  }
};

const useLanguage = () => {
  const context = React.useContext(LanguageContext);
  if (!context) {
    throw new Error('useLanguage must be used within a LanguageProvider');
  }
  return context;
};

const LanguageProvider = ({ children }) => {
  const [language, setLanguage] = useState(localStorage.getItem('language') || 'fr');

  const changeLanguage = (lang) => {
    setLanguage(lang);
    localStorage.setItem('language', lang);
  };

  const t = (key) => {
    return translations[language][key] || key;
  };

  return (
    <LanguageContext.Provider value={{ language, changeLanguage, t }}>
      {children}
    </LanguageContext.Provider>
  );
};

// Auth Context
const AuthContext = React.createContext();

const useAuth = () => {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};

const AuthProvider = ({ children }) => {
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [user, setUser] = useState(JSON.parse(localStorage.getItem('user') || 'null'));

  const login = (tokenData, userData) => {
    setToken(tokenData);
    setUser(userData);
    localStorage.setItem('token', tokenData);
    localStorage.setItem('user', JSON.stringify(userData));
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
    localStorage.removeItem('user');
  };

  const isAuthenticated = () => !!token;

  return (
    <AuthContext.Provider value={{ token, user, login, logout, isAuthenticated, setUser }}>
      {children}
    </AuthContext.Provider>
  );
};

// API Client
const apiClient = axios.create({
  baseURL: API,
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// PWA Install Component
const PWAInstallButton = () => {
  const [canInstall, setCanInstall] = useState(false);
  const { t } = useLanguage();

  useEffect(() => {
    const handleBeforeInstallPrompt = (e) => {
      e.preventDefault();
      setCanInstall(true);
    };

    const handleAppInstalled = () => {
      setCanInstall(false);
    };

    window.addEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
    window.addEventListener('appinstalled', handleAppInstalled);

    return () => {
      window.removeEventListener('beforeinstallprompt', handleBeforeInstallPrompt);
      window.removeEventListener('appinstalled', handleAppInstalled);
    };
  }, []);

  const handleInstall = () => {
    if (window.installJobCitePWA) {
      window.installJobCitePWA();
    }
  };

  if (!canInstall) return null;

  return (
    <div className="fixed bottom-20 left-4 z-50">
      <Card className="p-4 shadow-lg border-blue-200 bg-blue-50">
        <div className="flex items-center space-x-3">
          <div className="bg-blue-600 p-2 rounded-full">
            <Briefcase className="h-5 w-5 text-white" />
          </div>
          <div className="flex-1">
            <p className="text-sm font-medium text-blue-900">
              {t('language') === 'fr' ? 'Installer Job Cité' : 'Install Job Cité'}
            </p>
            <p className="text-xs text-blue-700">
              {t('language') === 'fr' ? 'Accès rapide sur votre téléphone' : 'Quick access on your phone'}
            </p>
          </div>
          <Button 
            size="sm" 
            onClick={handleInstall}
            className="bg-blue-600 hover:bg-blue-700"
          >
            {t('language') === 'fr' ? 'Installer' : 'Install'}
          </Button>
        </div>
      </Card>
    </div>
  );
};

// Components
const LanguageToggle = () => {
  const { language, changeLanguage } = useLanguage();
  
  return (
    <div className="flex items-center space-x-2 bg-white/80 backdrop-blur rounded-full p-1 shadow-sm">
      <button
        onClick={() => changeLanguage('fr')}
        className={`px-3 py-1 rounded-full text-sm font-medium transition-all ${
          language === 'fr' 
            ? 'bg-blue-600 text-white shadow-sm' 
            : 'text-gray-600 hover:text-gray-900'
        }`}
      >
        🇨🇦 FR
      </button>
      <button
        onClick={() => changeLanguage('en')}
        className={`px-3 py-1 rounded-full text-sm font-medium transition-all ${
          language === 'en' 
            ? 'bg-blue-600 text-white shadow-sm' 
            : 'text-gray-600 hover:text-gray-900'
        }`}
      >
        🇨🇦 EN
      </button>
    </div>
  );
};

const Header = () => {
  const { user, logout } = useAuth();
  const { t } = useLanguage();
  const navigate = useNavigate();

  return (
    <header className="bg-white shadow-lg border-b">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center py-4">
          <div 
            className="flex items-center space-x-2 cursor-pointer"
            onClick={() => navigate('/')}
          >
            <Briefcase className="h-8 w-8 text-blue-600" />
            <h1 className="text-2xl font-bold text-gray-900">Job Cité</h1>
            <Badge variant="secondary" className="text-xs">{t('montreal')}</Badge>
          </div>
          
          <div className="flex items-center space-x-4">
            <LanguageToggle />
            
            {user && (
              <div className="flex items-center space-x-4">
                {user.role === 'job_seeker' && (
                  <Button 
                    variant="ghost" 
                    size="sm"
                    onClick={() => navigate('/my-account')}
                    className="flex items-center space-x-1"
                  >
                    <User className="h-4 w-4" />
                    <span>{t('myAccount')}</span>
                  </Button>
                )}
                <div className="text-sm text-gray-700">
                  {t('hello')}, {user.email}
                </div>
                <Button 
                  variant="outline" 
                  size="sm"
                  onClick={logout}
                >
                  {t('logout')}
                </Button>
              </div>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};

const RoleSelectionLanding = ({ onRoleSelect }) => {
  const [showLogin, setShowLogin] = useState(false);
  const { login } = useAuth();
  const { t } = useLanguage();
  const [loginData, setLoginData] = useState({ email: '', password: '' });
  const [loginLoading, setLoginLoading] = useState(false);
  const [loginError, setLoginError] = useState('');

  const handleLogin = async (e) => {
    e.preventDefault();
    setLoginLoading(true);
    setLoginError('');

    try {
      const response = await apiClient.post('/api/auth/login', loginData);
      login(response.data.access_token, response.data.user);
    } catch (err) {
      setLoginError(err.response?.data?.detail || 'Erreur de connexion');
    } finally {
      setLoginLoading(false);
    }
  };

  if (showLogin) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
        <div className="absolute top-6 right-6">
          <LanguageToggle />
        </div>
        
        <Card className="w-full max-w-md">
          <CardHeader className="text-center">
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={() => setShowLogin(false)}
              className="absolute top-4 left-4"
            >
              {t('back')}
            </Button>
            
            <div className="flex justify-center mb-4">
              <Briefcase className="h-12 w-12 text-blue-600" />
            </div>
            <CardTitle className="text-2xl">{t('connection')}</CardTitle>
            <CardDescription>
              {t('connectToAccount')}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleLogin} className="space-y-4">
              <div>
                <Label htmlFor="email">{t('email')}</Label>
                <Input
                  id="email"
                  type="email"
                  value={loginData.email}
                  onChange={(e) => setLoginData({...loginData, email: e.target.value})}
                  required
                />
              </div>
              
              <div>
                <Label htmlFor="password">{t('password')}</Label>
                <Input
                  id="password"
                  type="password"
                  value={loginData.password}
                  onChange={(e) => setLoginData({...loginData, password: e.target.value})}
                  required
                />
              </div>

              {loginError && (
                <div className="text-sm text-red-600 bg-red-50 p-2 rounded">
                  {loginError}
                </div>
              )}

              <Button type="submit" className="w-full" disabled={loginLoading}>
                {loginLoading ? t('loading') : t('login')}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <PWAInstallButton />
      <div className="absolute top-6 right-6">
        <LanguageToggle />
      </div>
      
      <div className="max-w-6xl w-full">
        {/* Header */}
        <div className="text-center mb-12">
          <div className="flex justify-center mb-6">
            <Briefcase className="h-16 w-16 text-blue-600" />
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-4">{t('welcomeTitle')}</h1>
          <p className="text-xl text-gray-600 mb-2">{t('platformSubtitle')}</p>
          <Badge variant="secondary" className="text-lg px-4 py-2">🍁 {t('montreal')}</Badge>
        </div>

        {/* Role Selection Cards */}
        <div className="grid md:grid-cols-2 gap-8 max-w-5xl mx-auto">
          {/* Job Seeker Card */}
          <Card 
            className="cursor-pointer hover:shadow-xl transition-all duration-300 border-2 hover:border-blue-400 hover:scale-105"
            onClick={() => onRoleSelect('job_seeker')}
          >
            <CardHeader className="text-center pb-6">
              <div className="bg-blue-100 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-4">
                <User className="h-10 w-10 text-blue-600" />
              </div>
              <CardTitle className="text-2xl text-blue-900">{t('jobSeekerTitle')}</CardTitle>
              <CardDescription className="text-lg text-gray-600">
                {t('jobSeekerDesc')}
              </CardDescription>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="bg-blue-50 p-4 rounded-lg mb-4">
                <p className="text-sm text-blue-800 font-medium mb-2">{t('speciallyForYou')}</p>
                <ul className="space-y-2 text-sm text-gray-700">
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-green-500" />
                    {t('entryJobs')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-green-500" />
                    {t('softSkills')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-green-500" />
                    {t('nearbyJobs')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-green-500" />
                    {t('quickApplication')}
                  </li>
                </ul>
              </div>
              <Button className="w-full bg-blue-600 hover:bg-blue-700 text-lg py-6">
                <Heart className="h-5 w-5 mr-2" />
                {t('startSearch')}
              </Button>
            </CardContent>
          </Card>

          {/* Employer Card */}
          <Card 
            className="cursor-pointer hover:shadow-xl transition-all duration-300 border-2 hover:border-green-400 hover:scale-105"
            onClick={() => onRoleSelect('employer')}
          >
            <CardHeader className="text-center pb-6">
              <div className="bg-green-100 w-20 h-20 rounded-full flex items-center justify-center mx-auto mb-4">
                <Building className="h-10 w-10 text-green-600" />
              </div>
              <CardTitle className="text-2xl text-green-900">{t('employerTitle')}</CardTitle>
              <CardDescription className="text-lg text-gray-600">
                {t('employerDesc')}
              </CardDescription>
            </CardHeader>
            <CardContent className="pt-0">
              <div className="bg-green-50 p-4 rounded-lg mb-4">
                <p className="text-sm text-green-800 font-medium mb-2">{t('forYourCompany')}</p>
                <ul className="space-y-2 text-sm text-gray-700">
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-blue-500" />
                    {t('motivatedCandidates')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-blue-500" />
                    {t('simplePosting')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-blue-500" />
                    {t('skillsEvaluation')}
                  </li>
                  <li className="flex items-center">
                    <ChevronRight className="h-4 w-4 mr-2 text-blue-500" />
                    {t('directContact')}
                  </li>
                </ul>
              </div>
              <Button className="w-full bg-green-600 hover:bg-green-700 text-lg py-6">
                <Briefcase className="h-5 w-5 mr-2" />
                {t('publishJobs')}
              </Button>
            </CardContent>
          </Card>
        </div>

        {/* Bottom Info */}
        <div className="text-center mt-12">
          <p className="text-gray-600 mb-4">
            {t('alreadyAccount')} 
            <button 
              className="text-blue-600 hover:underline ml-2 font-medium"
              onClick={() => setShowLogin(true)}
            >
              {t('loginHere')}
            </button>
          </p>
          <div className="flex justify-center space-x-6 text-sm text-gray-500">
            <span>🏢 {t('companies')}</span>
            <span>👥 {t('jobs')}</span>
            <span>✨ {t('youth')}</span>
          </div>
        </div>
      </div>
    </div>
  );
};

const AuthForm = ({ role, onBack, onAuthSuccess }) => {
  const [isLogin, setIsLogin] = useState(false);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const { t } = useLanguage();

  const roleInfo = role === 'job_seeker' ? {
    title: t('jobSeekerAccount'),
    description: t('findFirstJob'),
    color: 'blue',
    icon: User
  } : {
    title: t('employerAccount'), 
    description: t('recruitMotivated'),
    color: 'green',
    icon: Building
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const endpoint = isLogin ? '/auth/login' : '/auth/register';
      const response = await apiClient.post(endpoint, { email, password });
      
      // If registering, automatically set the role
      if (!isLogin) {
        const token = response.data.access_token;
        await apiClient.post('/api/auth/select-role', { role }, {
          headers: { Authorization: `Bearer ${token}` }
        });
      }
      
      onAuthSuccess(response.data.access_token, { ...response.data.user, role });
    } catch (err) {
      setError(err.response?.data?.detail || 'Une erreur est survenue');
    } finally {
      setLoading(false);
    }
  };

  const IconComponent = roleInfo.icon;

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="absolute top-6 right-6">
        <LanguageToggle />
      </div>
      
      <Card className="w-full max-w-md">
        <CardHeader className="text-center">
          <Button 
            variant="ghost" 
            size="sm" 
            onClick={onBack}
            className="absolute top-4 left-4"
          >
            {t('back')}
          </Button>
          
          <div className={`flex justify-center mb-4 bg-${roleInfo.color}-100 w-16 h-16 rounded-full items-center mx-auto`}>
            <IconComponent className={`h-8 w-8 text-${roleInfo.color}-600`} />
          </div>
          <CardTitle className="text-2xl">{roleInfo.title}</CardTitle>
          <CardDescription>
            {isLogin ? t('connectToAccount') : roleInfo.description}
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <Label htmlFor="email">{t('email')}</Label>
              <Input
                id="email"
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                required
              />
            </div>
            
            <div>
              <Label htmlFor="password">{t('password')}</Label>
              <Input
                id="password"
                type="password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
              />
            </div>

            {error && (
              <div className="text-sm text-red-600 bg-red-50 p-2 rounded">
                {error}
              </div>
            )}

            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? t('loading') : (isLogin ? t('login') : t('register'))}
            </Button>
          </form>

          <div className="mt-4 text-center">
            <button
              className="text-sm text-blue-600 hover:underline"
              onClick={() => setIsLogin(!isLogin)}
            >
              {isLogin ? t('createNewAccount') : t('alreadyHaveAccount')}
            </button>
          </div>
        </CardContent>
      </Card>
    </div>
  );
};

const RoleSelection = () => {
  const { user, setUser } = useAuth();
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  const selectRole = async (role) => {
    setLoading(true);
    try {
      await apiClient.post('/api/auth/select-role', { role });
      setUser({ ...user, role });
      navigate('/');
    } catch (err) {
      console.error('Error selecting role:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100 flex items-center justify-center p-4">
      <div className="max-w-4xl w-full">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">Choisissez votre profil</h1>
          <p className="text-lg text-gray-600">Sélectionnez votre type de compte</p>
        </div>

        <div className="grid md:grid-cols-2 gap-6">
          <Card 
            className="cursor-pointer hover:shadow-lg transition-shadow border-2 hover:border-blue-300"
            onClick={() => !loading && selectRole('job_seeker')}
          >
            <CardHeader className="text-center">
              <User className="h-16 w-16 text-blue-600 mx-auto mb-4" />
              <CardTitle className="text-xl">Je cherche un emploi</CardTitle>
              <CardDescription>
                Trouvez des opportunités d'emploi d'entrée à Montréal
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-green-500" /> Parcourir les offres par quartier</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-green-500" /> Postuler rapidement</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-green-500" /> Mettre en avant vos soft skills</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-green-500" /> Communication directe avec employeurs</li>
              </ul>
            </CardContent>
          </Card>

          <Card 
            className="cursor-pointer hover:shadow-lg transition-shadow border-2 hover:border-green-300"
            onClick={() => !loading && selectRole('employer')}
          >
            <CardHeader className="text-center">
              <Building className="h-16 w-16 text-green-600 mx-auto mb-4" />
              <CardTitle className="text-xl">Je recrute</CardTitle>
              <CardDescription>
                Trouvez des candidats motivés pour des postes d'entrée
              </CardDescription>
            </CardHeader>
            <CardContent>
              <ul className="space-y-2 text-sm text-gray-600">
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-blue-500" /> Publier des offres d'emploi</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-blue-500" /> Gérer les candidatures</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-blue-500" /> Évaluer les soft skills</li>
                <li className="flex items-center"><ChevronRight className="h-4 w-4 mr-2 text-blue-500" /> Contact direct avec candidats</li>
              </ul>
            </CardContent>
          </Card>
        </div>

        {loading && (
          <div className="text-center mt-6">
            <div className="text-gray-600">Chargement...</div>
          </div>
        )}
      </div>
    </div>
  );
};

const MyAccount = () => {
  const { t, language } = useLanguage();
  const [activeTab, setActiveTab] = useState('applications');
  const [applications, setApplications] = useState([]);
  const [favorites, setFavorites] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (activeTab === 'applications') {
      loadApplications();
    } else if (activeTab === 'favorites') {
      loadFavorites();
    }
  }, [activeTab]);

  const loadApplications = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get('/applications/my-applications');
      setApplications(response.data);
    } catch (err) {
      console.error('Error loading applications:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadFavorites = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get('/favorites');
      setFavorites(response.data);
    } catch (err) {
      console.error('Error loading favorites:', err);
    } finally {
      setLoading(false);
    }
  };

  const removeFavorite = async (jobId) => {
    try {
      await apiClient.delete(`/favorites/${jobId}`);
      loadFavorites(); // Refresh favorites
      alert(language === 'fr' ? 'Favori supprimé!' : 'Favorite removed!');
    } catch (err) {
      alert(err.response?.data?.detail || (language === 'fr' ? 'Erreur lors de la suppression' : 'Error removing favorite'));
    }
  };

  const applyToJob = async (jobId) => {
    try {
      await apiClient.post('/applications', { 
        job_id: jobId,
        message: language === 'fr' 
          ? "Je suis très intéressé(e) par cette opportunité!" 
          : "I am very interested in this opportunity!"
      });
      alert(language === 'fr' ? 'Candidature envoyée avec succès!' : 'Application sent successfully!');
      loadFavorites(); // Refresh to show updated status
    } catch (err) {
      alert(err.response?.data?.detail || (language === 'fr' ? 'Erreur lors de la candidature' : 'Error applying to job'));
    }
  };

  const getStatusBadgeColor = (status) => {
    const statusMap = {
      'pending': 'bg-yellow-100 text-yellow-800',
      'reviewed': 'bg-blue-100 text-blue-800',
      'contacted': 'bg-purple-100 text-purple-800',
      'accepted': 'bg-green-100 text-green-800',
      'rejected': 'bg-red-100 text-red-800'
    };
    return statusMap[status] || 'bg-gray-100 text-gray-800';
  };

  const getStatusLabel = (status) => {
    const statusLabels = {
      'pending': language === 'fr' ? 'En attente' : 'Pending',
      'reviewed': language === 'fr' ? 'Examiné' : 'Reviewed',
      'contacted': language === 'fr' ? 'Contacté' : 'Contacted',
      'accepted': language === 'fr' ? 'Accepté' : 'Accepted',
      'rejected': language === 'fr' ? 'Refusé' : 'Rejected'
    };
    return statusLabels[status] || status;
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">
            {language === 'fr' ? '👤 Mon Compte' : '👤 My Account'}
          </h2>
          <p className="text-gray-600">
            {language === 'fr' 
              ? 'Suivez vos candidatures et gérez vos emplois favoris'
              : 'Track your applications and manage your favorite jobs'
            }
          </p>
        </div>

        {/* Tabs */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="flex space-x-8">
              <button
                onClick={() => setActiveTab('applications')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'applications'
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <History className="h-4 w-4 inline mr-2" />
                {language === 'fr' ? 'Mes Candidatures' : 'My Applications'}
              </button>
              <button
                onClick={() => setActiveTab('favorites')}
                className={`py-2 px-1 border-b-2 font-medium text-sm ${
                  activeTab === 'favorites'
                    ? 'border-purple-500 text-purple-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                }`}
              >
                <BookmarkCheck className="h-4 w-4 inline mr-2" />
                {language === 'fr' ? 'Mes Favoris' : 'My Favorites'}
              </button>
            </nav>
          </div>
        </div>

        {/* Content */}
        {loading ? (
          <div className="text-center py-8">
            <div className="text-gray-600">
              {language === 'fr' ? 'Chargement...' : 'Loading...'}
            </div>
          </div>
        ) : (
          <>
            {/* Applications Tab */}
            {activeTab === 'applications' && (
              <div>
                {applications.length === 0 ? (
                  <Card>
                    <CardContent className="text-center py-12">
                      <History className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-600 text-lg mb-2">
                        {language === 'fr' ? 'Aucune candidature' : 'No Applications'}
                      </p>
                      <p className="text-gray-500">
                        {language === 'fr' 
                          ? 'Vous n\'avez pas encore postulé à des emplois'
                          : 'You haven\'t applied to any jobs yet'
                        }
                      </p>
                    </CardContent>
                  </Card>
                ) : (
                  <div className="space-y-4">
                    {applications.map((application) => (
                      <Card key={application.id} className="hover:shadow-md transition-shadow">
                        <CardContent className="p-6">
                          <div className="flex justify-between items-start mb-4">
                            <div>
                              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                                {application.job_title}
                              </h3>
                              <div className="flex items-center text-sm text-gray-600 mb-2">
                                <Building className="h-4 w-4 mr-1" />
                                {application.company_name}
                                <MapPin className="h-4 w-4 ml-4 mr-1" />
                                {application.job_neighborhood}
                              </div>
                              <p className="text-sm text-gray-700">
                                {language === 'fr' ? 'Postulé le' : 'Applied on'}: {' '}
                                {new Date(application.applied_at).toLocaleDateString(language === 'fr' ? 'fr-FR' : 'en-US')}
                              </p>
                            </div>
                            <div className="flex items-center space-x-2">
                              <Badge className={getStatusBadgeColor(application.status)}>
                                {getStatusLabel(application.status)}
                              </Badge>
                            </div>
                          </div>

                          {application.job_description && (
                            <p className="text-sm text-gray-600 mb-3">
                              {application.job_description.substring(0, 150)}...
                            </p>
                          )}

                          {application.company_description && (
                            <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-3">
                              <p className="text-xs text-blue-800">
                                <Building className="h-3 w-3 inline mr-1" />
                                {application.company_description.substring(0, 100)}...
                              </p>
                            </div>
                          )}

                          <div className="flex space-x-2">
                            {application.salary_range && (
                              <Badge variant="outline" className="text-xs">
                                💰 {application.salary_range}
                              </Badge>
                            )}
                            <Badge variant="outline" className="text-xs">
                              📋 {application.job_type}
                            </Badge>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </div>
            )}

            {/* Favorites Tab */}
            {activeTab === 'favorites' && (
              <div>
                {favorites.length === 0 ? (
                  <Card>
                    <CardContent className="text-center py-12">
                      <BookmarkCheck className="h-16 w-16 text-gray-400 mx-auto mb-4" />
                      <p className="text-gray-600 text-lg mb-2">
                        {language === 'fr' ? 'Aucun favori' : 'No Favorites'}
                      </p>
                      <p className="text-gray-500">
                        {language === 'fr' 
                          ? 'Ajoutez des emplois à vos favoris pour les retrouver facilement'
                          : 'Add jobs to your favorites to find them easily'
                        }
                      </p>
                    </CardContent>
                  </Card>
                ) : (
                  <div className="space-y-4">
                    {favorites.map((job) => (
                      <Card key={job.id} className="hover:shadow-md transition-shadow">
                        <CardContent className="p-6">
                          <div className="flex justify-between items-start mb-4">
                            <div>
                              <h3 className="text-xl font-semibold text-gray-900 mb-2">
                                {job.title}
                              </h3>
                              <div className="flex items-center text-sm text-gray-600 mb-2">
                                <Building className="h-4 w-4 mr-1" />
                                {job.company_name}
                                <MapPin className="h-4 w-4 ml-4 mr-1" />
                                {job.neighborhood}
                              </div>
                              <p className="text-sm text-gray-700">
                                {language === 'fr' ? 'Ajouté aux favoris le' : 'Added to favorites on'}: {' '}
                                {new Date(job.favorited_at).toLocaleDateString(language === 'fr' ? 'fr-FR' : 'en-US')}
                              </p>
                            </div>
                            <div className="flex items-center space-x-2">
                              {job.already_applied && (
                                <Badge className={getStatusBadgeColor(job.application_status)}>
                                  {getStatusLabel(job.application_status)}
                                </Badge>
                              )}
                            </div>
                          </div>

                          <p className="text-sm text-gray-600 mb-3">
                            {job.description.substring(0, 150)}...
                          </p>

                          {job.company_description && (
                            <div className="bg-blue-50 border border-blue-200 rounded p-3 mb-3">
                              <p className="text-xs text-blue-800">
                                <Building className="h-3 w-3 inline mr-1" />
                                {job.company_description.substring(0, 100)}...
                              </p>
                            </div>
                          )}

                          <div className="flex justify-between items-center">
                            <div className="flex space-x-2">
                              {job.salary_range && (
                                <Badge variant="outline" className="text-xs">
                                  💰 {job.salary_range}
                                </Badge>
                              )}
                              {job.benefits_offered && (
                                <Badge variant="outline" className="text-xs">
                                  🎁 {language === 'fr' ? 'Avantages' : 'Benefits'}
                                </Badge>
                              )}
                            </div>
                            <div className="flex space-x-2">
                              <Button 
                                variant="outline" 
                                size="sm"
                                onClick={() => removeFavorite(job.id)}
                                className="text-red-600 border-red-300 hover:bg-red-50"
                              >
                                <Bookmark className="h-4 w-4 mr-1" />
                                {language === 'fr' ? 'Retirer' : 'Remove'}
                              </Button>
                              {!job.already_applied ? (
                                <Button 
                                  size="sm"
                                  onClick={() => applyToJob(job.id)}
                                  className="bg-blue-600 hover:bg-blue-700"
                                >
                                  <Heart className="h-4 w-4 mr-1" />
                                  {language === 'fr' ? 'Postuler' : 'Apply'}
                                </Button>
                              ) : (
                                <Button 
                                  size="sm"
                                  variant="outline"
                                  disabled
                                >
                                  ✓ {language === 'fr' ? 'Déjà postulé' : 'Already Applied'}
                                </Button>
                              )}
                            </div>
                          </div>
                        </CardContent>
                      </Card>
                    ))}
                  </div>
                )}
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

const JobSeekerDashboard = () => {
  const { t, language } = useLanguage();
  const { user } = useAuth();
  const [jobs, setJobs] = useState([]);
  const [recommendedJobs, setRecommendedJobs] = useState([]);
  const [favorites, setFavorites] = useState(new Set());
  const [profile, setProfile] = useState(null);
  const [profileLoading, setProfileLoading] = useState(true); // Add loading state
  const [loading, setLoading] = useState(true);
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);
  const [showRecommendations, setShowRecommendations] = useState(true);
  const [filters, setFilters] = useState({ neighborhood: '', job_type: '' });
  const [staticData, setStaticData] = useState({
    neighborhoods: [],
    jobTypes: [],
    softSkills: []
  });

  useEffect(() => {
    loadStaticData();
    loadProfile();
    loadJobs();
    loadFavorites();
  }, []);

  useEffect(() => {
    if (profile && user) {
      loadRecommendations();
    }
  }, [profile, user]);

  useEffect(() => {
    loadJobs();
  }, [filters]);

  const loadStaticData = async () => {
    try {
      const [neighborhoods, jobTypes, softSkills] = await Promise.all([
        apiClient.get('/data/neighborhoods'),
        apiClient.get('/data/job-types'),
        apiClient.get('/data/soft-skills')
      ]);
      
      setStaticData({
        neighborhoods: neighborhoods.data,
        jobTypes: jobTypes.data,
        softSkills: softSkills.data
      });
    } catch (err) {
      console.error('Error loading static data:', err);
    }
  };

  const loadProfile = async () => {
    setProfileLoading(true); // Start loading
    try {
      const response = await apiClient.get('/profiles/job-seeker');
      setProfile(response.data);
    } catch (err) {
      // Only log errors that are not 404 (no profile exists is normal)
      if (err.response?.status !== 404) {
        console.error('Error loading profile:', err);
      }
      // If 404, profile is null (no profile exists yet)
      setProfile(null);
    } finally {
      setProfileLoading(false); // Finish loading
    }
  };

  const loadFavorites = async () => {
    try {
      const response = await apiClient.get('/favorites');
      const favoriteIds = new Set(response.data.map(job => job.id));
      setFavorites(favoriteIds);
    } catch (err) {
      // Ignore 403/401 errors (user not authenticated yet) and 404 errors (no favorites)
      if (err.response?.status !== 403 && err.response?.status !== 401 && err.response?.status !== 404) {
        console.error('Error loading favorites:', err);
      }
    }
  };

  const loadRecommendations = async () => {
    if (!user?.id) return;
    
    setLoadingRecommendations(true);
    try {
      const response = await apiClient.get(`/matching/suggestions/jobs/${user.id}?limit=5`);
      setRecommendedJobs(response.data);
    } catch (err) {
      console.error('Error loading recommendations:', err);
    } finally {
      setLoadingRecommendations(false);
    }
  };

  const loadJobs = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (filters.neighborhood && filters.neighborhood !== 'all') params.append('neighborhood', filters.neighborhood);
      if (filters.job_type && filters.job_type !== 'all') params.append('job_type', filters.job_type);
      
      const response = await apiClient.get(`/jobs?${params.toString()}`);
      setJobs(response.data);
    } catch (err) {
      console.error('Error loading jobs:', err);
    } finally {
      setLoading(false);
    }
  };

  const toggleFavorite = async (jobId) => {
    try {
      if (favorites.has(jobId)) {
        await apiClient.delete(`/favorites/${jobId}`);
        setFavorites(prev => {
          const newFavorites = new Set(prev);
          newFavorites.delete(jobId);
          return newFavorites;
        });
      } else {
        await apiClient.post('/favorites', { job_id: jobId });
        setFavorites(prev => new Set(prev).add(jobId));
      }
    } catch (err) {
      alert(err.response?.data?.detail || (language === 'fr' ? 'Erreur lors de la gestion des favoris' : 'Error managing favorites'));
    }
  };

  const applyToJob = async (jobId) => {
    try {
      await apiClient.post('/applications', { 
        job_id: jobId,
        message: language === 'fr' 
          ? "Je suis très intéressé(e) par cette opportunité!" 
          : "I am very interested in this opportunity!"
      });
      alert(language === 'fr' ? 'Candidature envoyée avec succès!' : 'Application sent successfully!');
      loadJobs(); // Refresh to show updated application status
      loadRecommendations(); // Refresh recommendations
    } catch (err) {
      alert(err.response?.data?.detail || (language === 'fr' ? 'Erreur lors de la candidature' : 'Error applying to job'));
    }
  };

  const getCompatibilityColor = (percentage) => {
    if (percentage >= 80) return 'text-green-600';
    if (percentage >= 60) return 'text-blue-600';
    if (percentage >= 40) return 'text-yellow-600';
    return 'text-gray-600';
  };

  const getCompatibilityBadgeColor = (percentage) => {
    if (percentage >= 80) return 'bg-green-100 text-green-800 border-green-200';
    if (percentage >= 60) return 'bg-blue-100 text-blue-800 border-blue-200';
    if (percentage >= 40) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  // Show loading while checking for profile
  if (profileLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">
            {language === 'fr' ? 'Chargement de votre profil...' : 'Loading your profile...'}
          </p>
        </div>
      </div>
    );
  }

  // Show profile creation form only if profile doesn't exist AND we're done loading
  if (!profile && !profileLoading) {
    return <JobSeekerProfileForm onProfileCreated={setProfile} staticData={staticData} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-2">
            {t('hello')} {profile.first_name}! 👋
          </h2>
          <p className="text-gray-600">
            {t('discoverOpportunities')}
          </p>
        </div>

        {/* Recommended Jobs Section */}
        {showRecommendations && (
          <Card className="mb-8 border-blue-200 bg-gradient-to-r from-blue-50 to-indigo-50">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center text-blue-900">
                  <Star className="h-5 w-5 mr-2 text-yellow-500" />
                  {language === 'fr' ? '🎯 Emplois recommandés pour vous' : '🎯 Recommended Jobs for You'}
                </CardTitle>
                <Button 
                  variant="ghost" 
                  size="sm"
                  onClick={() => setShowRecommendations(false)}
                  className="text-blue-700 hover:text-blue-900"
                >
                  ×
                </Button>
              </div>
              <CardDescription className="text-blue-700">
                {language === 'fr' 
                  ? 'Ces emplois correspondent parfaitement à votre profil et vos préférences'
                  : 'These jobs perfectly match your profile and preferences'
                }
              </CardDescription>
            </CardHeader>
            <CardContent>
              {loadingRecommendations ? (
                <div className="text-center py-4">
                  <div className="text-blue-700">
                    {language === 'fr' ? 'Calcul des meilleures correspondances...' : 'Calculating best matches...'}
                  </div>
                </div>
              ) : recommendedJobs.length === 0 ? (
                <div className="text-center py-4">
                  <Star className="h-8 w-8 text-blue-400 mx-auto mb-2" />
                  <p className="text-blue-700">
                    {language === 'fr' 
                      ? 'Aucune recommandation disponible pour le moment' 
                      : 'No recommendations available at the moment'
                    }
                  </p>
                </div>
              ) : (
                <div className="grid gap-4">
                  {recommendedJobs.map((job) => (
                    <Card key={job.id} className="border border-blue-200 hover:shadow-md transition-shadow bg-white">
                      <CardContent className="p-4">
                        <div className="flex justify-between items-start mb-3">
                          <div className="flex-1">
                            <h3 className="font-semibold text-gray-900 mb-1">{job.title}</h3>
                            <div className="flex items-center text-sm text-gray-600 mb-2">
                              <Building className="h-4 w-4 mr-1" />
                              {job.company_name}
                              <MapPin className="h-4 w-4 ml-3 mr-1" />
                              {job.neighborhood}
                            </div>
                          </div>
                          <div className="flex items-center space-x-2">
                            <div className={`px-3 py-1 rounded-full text-sm font-medium border ${getCompatibilityBadgeColor(job.match_percentage)}`}>
                              {job.match_percentage}% {language === 'fr' ? 'compatible' : 'match'}
                            </div>
                          </div>
                        </div>

                        {/* Compatibility Breakdown */}
                        <div className="grid grid-cols-3 gap-2 mb-3 text-xs">
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(job.score_breakdown?.geographic * 100)}`}>
                              {Math.round((job.score_breakdown?.geographic || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Localisation' : 'Location'}
                            </div>
                          </div>
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(job.score_breakdown?.soft_skills * 100)}`}>
                              {Math.round((job.score_breakdown?.soft_skills || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Qualités' : 'Skills'}
                            </div>
                          </div>
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(job.score_breakdown?.availability * 100)}`}>
                              {Math.round((job.score_breakdown?.availability || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Disponibilité' : 'Availability'}
                            </div>
                          </div>
                        </div>

                        <p className="text-sm text-gray-700 mb-3 line-clamp-2">
                          {job.description}
                        </p>

                        {/* Company highlights */}
                        {job.company_description && (
                          <div className="bg-blue-50 border border-blue-200 rounded p-2 mb-3">
                            <p className="text-xs text-blue-800">
                              <Building className="h-3 w-3 inline mr-1" />
                              {job.company_description.substring(0, 120)}...
                            </p>
                          </div>
                        )}

                        <div className="flex justify-between items-center">
                          <div className="flex space-x-2">
                            {job.salary_range && (
                              <Badge variant="outline" className="text-xs">
                                💰 {job.salary_range}
                              </Badge>
                            )}
                            {job.benefits_offered && (
                              <Badge variant="outline" className="text-xs">
                                🎁 {language === 'fr' ? 'Avantages' : 'Benefits'}
                              </Badge>
                            )}
                          </div>
                          <div className="flex space-x-2">
                            <Button 
                              variant="outline"
                              size="sm"
                              onClick={() => toggleFavorite(job.id)}
                              className={favorites.has(job.id) 
                                ? "text-purple-600 border-purple-300 bg-purple-50" 
                                : "text-gray-600 border-gray-300 hover:bg-gray-50"
                              }
                            >
                              {favorites.has(job.id) ? (
                                <BookmarkCheck className="h-4 w-4 mr-1" />
                              ) : (
                                <Bookmark className="h-4 w-4 mr-1" />
                              )}
                              {favorites.has(job.id) 
                                ? (language === 'fr' ? 'Favori' : 'Saved') 
                                : (language === 'fr' ? 'Sauver' : 'Save')
                              }
                            </Button>
                            <Button 
                              size="sm"
                              onClick={() => applyToJob(job.id)}
                              className="bg-blue-600 hover:bg-blue-700"
                            >
                              <Heart className="h-4 w-4 mr-1" />
                              {language === 'fr' ? 'Postuler' : 'Apply'}
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                  
                  <div className="text-center pt-2">
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={loadRecommendations}
                      className="text-blue-600 border-blue-300 hover:bg-blue-50"
                    >
                      {language === 'fr' ? '🔄 Actualiser les recommandations' : '🔄 Refresh Recommendations'}
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Filters */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center">
              <MapPin className="h-5 w-5 mr-2" />
              Filtrer les emplois
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid md:grid-cols-2 gap-4">
              <div>
                <Label htmlFor="neighborhood">Quartier</Label>
                <Select 
                  value={filters.neighborhood} 
                  onValueChange={(value) => setFilters({...filters, neighborhood: value})}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Tous les quartiers" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">Tous les quartiers</SelectItem>
                    {staticData.neighborhoods.map((neighborhood) => (
                      <SelectItem key={neighborhood} value={neighborhood}>
                        {neighborhood}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
              
              <div>
                <Label htmlFor="job_type">Type d'emploi</Label>
                <Select 
                  value={filters.job_type} 
                  onValueChange={(value) => setFilters({...filters, job_type: value})}
                >
                  <SelectTrigger>
                    <SelectValue placeholder="Tous les types" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">Tous les types</SelectItem>
                    {staticData.jobTypes.map((jobType) => (
                      <SelectItem key={jobType.value} value={jobType.value}>
                        {jobType.label}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Job Listings */}
        {loading ? (
          <div className="text-center py-8">
            <div className="text-gray-600">Chargement des emplois...</div>
          </div>
        ) : (
          <div className="grid gap-6">
            {jobs.length === 0 ? (
              <Card>
                <CardContent className="text-center py-8">
                  <Briefcase className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                  <p className="text-gray-600">Aucun emploi trouvé avec ces filtres.</p>
                </CardContent>
              </Card>
            ) : (
              jobs.map((job) => (
                <Card key={job.id} className="hover:shadow-lg transition-shadow">
                  <CardHeader>
                    <div className="flex justify-between items-start">
                      <div>
                        <CardTitle className="text-xl text-gray-900">
                          {job.title}
                        </CardTitle>
                        <CardDescription className="flex items-center mt-2">
                          <Building className="h-4 w-4 mr-1" />
                          {job.company_name || 'Entreprise'}
                          <MapPin className="h-4 w-4 ml-4 mr-1" />
                          {job.neighborhood}
                        </CardDescription>
                      </div>
                      <Badge variant={job.job_type === 'restaurant' ? 'default' : 'secondary'}>
                        {staticData.jobTypes.find(jt => jt.value === job.job_type)?.label || job.job_type}
                      </Badge>
                    </div>
                  </CardHeader>
                  <CardContent>
                    <p className="text-gray-700 mb-4">{job.description}</p>
                    
                    {/* Company Information Section */}
                    {(job.company_description || job.company_culture || job.benefits_offered) && (
                      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
                        <h4 className="font-medium text-blue-900 mb-2 flex items-center">
                          <Building className="h-4 w-4 mr-1" />
                          À propos de {job.company_name}
                        </h4>
                        
                        {job.company_description && (
                          <p className="text-sm text-blue-800 mb-2">
                            {job.company_description.substring(0, 150)}
                            {job.company_description.length > 150 ? '...' : ''}
                          </p>
                        )}
                        
                        {job.benefits_offered && (
                          <div className="mb-2">
                            <p className="text-xs font-medium text-blue-900">🎁 Avantages :</p>
                            <p className="text-xs text-blue-700">
                              {job.benefits_offered.substring(0, 100)}
                              {job.benefits_offered.length > 100 ? '...' : ''}
                            </p>
                          </div>
                        )}
                        
                        <div className="flex flex-wrap gap-1 mt-2">
                          {job.company_size && (
                            <Badge variant="outline" className="text-xs">
                              {job.company_size}
                            </Badge>
                          )}
                          {job.industry_sector && (
                            <Badge variant="outline" className="text-xs">
                              {job.industry_sector}
                            </Badge>
                          )}
                          {job.languages_required && job.languages_required.length > 0 && (
                            <Badge variant="outline" className="text-xs">
                              🗣️ {job.languages_required.join(', ')}
                            </Badge>
                          )}
                        </div>
                      </div>
                    )}
                    
                    <div className="flex flex-wrap gap-2 mb-4">
                      {job.salary_range && (
                        <Badge variant="outline" className="flex items-center">
                          💰 {job.salary_range}
                        </Badge>
                      )}
                      {job.hours_required && (
                        <Badge variant="outline" className="flex items-center">
                          <Clock className="h-3 w-3 mr-1" />
                          {job.hours_required}
                        </Badge>
                      )}
                      {job.training_provided && (
                        <Badge variant="outline" className="flex items-center">
                          📚 Formation fournie
                        </Badge>
                      )}
                    </div>

                    <div className="flex justify-between items-center">
                      <div className="text-sm text-gray-500">
                        {t('published')} {new Date(job.created_at).toLocaleDateString(language === 'fr' ? 'fr-FR' : 'en-US')}
                      </div>
                      
                      <div className="flex space-x-2">
                        <Button 
                          variant="outline"
                          size="sm"
                          onClick={() => toggleFavorite(job.id)}
                          className={favorites.has(job.id) 
                            ? "text-purple-600 border-purple-300 bg-purple-50" 
                            : "text-gray-600 border-gray-300 hover:bg-gray-50"
                          }
                        >
                          {favorites.has(job.id) ? (
                            <BookmarkCheck className="h-4 w-4 mr-1" />
                          ) : (
                            <Bookmark className="h-4 w-4 mr-1" />
                          )}
                          {favorites.has(job.id) 
                            ? (language === 'fr' ? 'Favori' : 'Saved') 
                            : (language === 'fr' ? 'Sauver' : 'Save')
                          }
                        </Button>
                        <Button 
                          onClick={() => applyToJob(job.id)}
                          className="bg-blue-600 hover:bg-blue-700"
                        >
                          <Heart className="h-4 w-4 mr-1" />
                          {t('apply')}
                        </Button>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        )}
      </div>
    </div>
  );
};

// Montreal Neighborhoods with approximate coordinates - EXPANDED LIST
const MONTREAL_NEIGHBORHOODS_COORDS = {
  // Arrondissements principaux
  'Ville-Marie (Centre-Ville)': { lat: 45.5017, lng: -73.5673, bounds: { north: 45.515, south: 45.490, east: -73.550, west: -73.585 }},
  'Le Plateau-Mont-Royal': { lat: 45.5196, lng: -73.5738, bounds: { north: 45.535, south: 45.505, east: -73.560, west: -73.590 }},
  'Rosemont-La Petite-Patrie': { lat: 45.5547, lng: -73.5825, bounds: { north: 45.570, south: 45.540, east: -73.565, west: -73.600 }},
  'Villeray-Saint-Michel-Parc-Extension': { lat: 45.5580, lng: -73.6183, bounds: { north: 45.580, south: 45.535, east: -73.600, west: -73.640 }},
  'Côte-des-Neiges-Notre-Dame-de-Grâce': { lat: 45.4942, lng: -73.6292, bounds: { north: 45.510, south: 45.475, east: -73.610, west: -73.650 }},
  'Ahuntsic-Cartierville': { lat: 45.5488, lng: -73.6589, bounds: { north: 45.570, south: 45.525, east: -73.635, west: -73.685 }},
  'Mercier-Hochelaga-Maisonneuve': { lat: 45.5372, lng: -73.5344, bounds: { north: 45.555, south: 45.520, east: -73.515, west: -73.555 }},
  'Saint-Laurent': { lat: 45.5088, lng: -73.6677, bounds: { north: 45.530, south: 45.485, east: -73.645, west: -73.695 }},
  'Verdun': { lat: 45.4629, lng: -73.5673, bounds: { north: 45.480, south: 45.445, east: -73.545, west: -73.590 }},
  'LaSalle': { lat: 45.4193, lng: -73.6289, bounds: { north: 45.440, south: 45.400, east: -73.605, west: -73.655 }},
  'Outremont': { lat: 45.5191, lng: -73.6103, bounds: { north: 45.535, south: 45.505, east: -73.595, west: -73.625 }},
  'Westmount': { lat: 45.4849, lng: -73.5931, bounds: { north: 45.500, south: 45.470, east: -73.575, west: -73.610 }},
  'Saint-Léonard': { lat: 45.5879, lng: -73.5947, bounds: { north: 45.605, south: 45.570, east: -73.575, west: -73.615 }},
  'Anjou': { lat: 45.6110, lng: -73.5615, bounds: { north: 45.630, south: 45.590, east: -73.540, west: -73.580 }},
  'Montréal-Nord': { lat: 45.6146, lng: -73.6270, bounds: { north: 45.635, south: 45.595, east: -73.605, west: -73.650 }},
  'Lachine': { lat: 45.4403, lng: -73.6706, bounds: { north: 45.460, south: 45.420, east: -73.650, west: -73.690 }},
  
  // Quartiers spécifiques populaires
  'Vieux-Montréal': { lat: 45.5081, lng: -73.5550, bounds: { north: 45.515, south: 45.500, east: -73.545, west: -73.565 }},
  'Mile-End': { lat: 45.5230, lng: -73.5950, bounds: { north: 45.535, south: 45.510, east: -73.580, west: -73.610 }},
  'Saint-Henri': { lat: 45.4741, lng: -73.5863, bounds: { north: 45.485, south: 45.465, east: -73.575, west: -73.595 }},
  'Griffintown': { lat: 45.4938, lng: -73.5617, bounds: { north: 45.500, south: 45.485, east: -73.555, west: -73.570 }},
  'Hochelaga': { lat: 45.5465, lng: -73.5387, bounds: { north: 45.555, south: 45.535, east: -73.525, west: -73.555 }},
  'Little Italy': { lat: 45.5362, lng: -73.6018, bounds: { north: 45.545, south: 45.525, east: -73.590, west: -73.615 }},
  'Quartier des Spectacles': { lat: 45.5084, lng: -73.5684, bounds: { north: 45.515, south: 45.500, east: -73.560, west: -73.575 }},
  'Parc-Extension': { lat: 45.5311, lng: -73.6293, bounds: { north: 45.540, south: 45.520, east: -73.620, west: -73.640 }},
  'Notre-Dame-de-Grâce (NDG)': { lat: 45.4804, lng: -73.6138, bounds: { north: 45.495, south: 45.465, east: -73.600, west: -73.630 }}
};

// Function to detect neighborhood from coordinates
const detectNeighborhoodFromCoords = (lat, lng) => {
  let closestNeighborhood = 'Autre';
  let minDistance = Infinity;

  for (const [neighborhood, data] of Object.entries(MONTREAL_NEIGHBORHOODS_COORDS)) {
    // Check if coordinates are within bounds first (more accurate)
    if (lat >= data.bounds.south && lat <= data.bounds.north && 
        lng >= data.bounds.west && lng <= data.bounds.east) {
      return neighborhood;
    }

    // Calculate distance as fallback
    const distance = Math.sqrt(
      Math.pow(lat - data.lat, 2) + Math.pow(lng - data.lng, 2)
    );

    if (distance < minDistance) {
      minDistance = distance;
      closestNeighborhood = neighborhood;
    }
  }

  // If closest neighborhood is too far (outside Montreal), return 'Autre'
  return minDistance < 0.05 ? closestNeighborhood : 'Autre';
};

const JobSeekerProfileForm = ({ onProfileCreated, staticData }) => {
  const { t, language } = useLanguage();
  const [formData, setFormData] = useState({
    first_name: '',
    last_name: '',
    phone: '',
    neighborhoods: [],
    other_neighborhood: '', // New field for custom neighborhood
    soft_skills: [],
    motivation_text: '',
    availability_days: [],
    availability_hours: 'flexible',
    work_time_preference: 'partTime', // New field for work time preference
    start_date_availability: 'flexible', // New field for start date
    experiences: [] // New field for experiences
  });
  const [loading, setLoading] = useState(false);
  const [locationState, setLocationState] = useState({
    detecting: false,
    detected: false,
    error: null,
    detectedNeighborhood: null
  });

  // Experience management functions
  const addExperience = () => {
    const newExperience = {
      id: Date.now(),
      title: '',
      type: 'school',
      description: '',
      time_period: ''
    };
    setFormData(prev => ({
      ...prev,
      experiences: [...prev.experiences, newExperience]
    }));
  };

  const updateExperience = (id, field, value) => {
    setFormData(prev => ({
      ...prev,
      experiences: prev.experiences.map(exp =>
        exp.id === id ? { ...exp, [field]: value } : exp
      )
    }));
  };

  const removeExperience = (id) => {
    setFormData(prev => ({
      ...prev,
      experiences: prev.experiences.filter(exp => exp.id !== id)
    }));
  };

  const experienceTypes = [
    { value: 'school', label: t('school') },
    { value: 'sports', label: t('sports') },
    { value: 'volunteer', label: t('volunteer') },
    { value: 'personal', label: t('personal') },
    { value: 'community', label: t('community') },
    { value: 'family', label: t('family') },
    { value: 'other', label: t('other') }
  ];

  // Geolocation detection function
  const detectLocation = async () => {
    if (!navigator.geolocation) {
      setLocationState({
        detecting: false,
        detected: false,
        error: language === 'fr' ? 'Géolocalisation non supportée' : 'Geolocation not supported',
        detectedNeighborhood: null
      });
      return;
    }

    setLocationState(prev => ({ ...prev, detecting: true, error: null }));

    const options = {
      enableHighAccuracy: true,
      timeout: 10000,
      maximumAge: 300000 // 5 minutes
    };

    try {
      const position = await new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(resolve, reject, options);
      });

      const { latitude, longitude } = position.coords;
      const detectedNeighborhood = detectNeighborhoodFromCoords(latitude, longitude);
      
      setLocationState({
        detecting: false,
        detected: true,
        error: null,
        detectedNeighborhood
      });

      // Auto-select the detected neighborhood if it's not 'Autre'
      if (detectedNeighborhood !== 'Autre') {
        setFormData(prev => ({
          ...prev,
          neighborhoods: [...prev.neighborhoods, detectedNeighborhood].filter((item, index, arr) => arr.indexOf(item) === index)
        }));
      }

    } catch (error) {
      let errorMessage;
      switch (error.code) {
        case error.PERMISSION_DENIED:
          errorMessage = language === 'fr' 
            ? 'Permission de géolocalisation refusée' 
            : 'Geolocation permission denied';
          break;
        case error.POSITION_UNAVAILABLE:
          errorMessage = language === 'fr' 
            ? 'Position non disponible' 
            : 'Position unavailable';
          break;
        case error.TIMEOUT:
          errorMessage = language === 'fr' 
            ? 'Délai d\'attente dépassé' 
            : 'Location timeout';
          break;
        default:
          errorMessage = language === 'fr' 
            ? 'Erreur de géolocalisation' 
            : 'Geolocation error';
      }

      setLocationState({
        detecting: false,
        detected: false,
        error: errorMessage,
        detectedNeighborhood: null
      });
    }
  };

  const availabilityDays = [
    { value: 'monday', label: t('monday') },
    { value: 'tuesday', label: t('tuesday') },
    { value: 'wednesday', label: t('wednesday') },
    { value: 'thursday', label: t('thursday') },
    { value: 'friday', label: t('friday') },
    { value: 'saturday', label: t('saturday') },
    { value: 'sunday', label: t('sunday') }
  ];

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      // Process neighborhoods - if "Autre" is selected and custom neighborhood is provided
      let finalNeighborhoods = [...formData.neighborhoods];
      if (formData.neighborhoods.includes('Autre') && formData.other_neighborhood.trim()) {
        // Replace "Autre" with the custom neighborhood
        finalNeighborhoods = finalNeighborhoods.filter(n => n !== 'Autre');
        finalNeighborhoods.push(formData.other_neighborhood.trim());
      }

      const submitData = {
        ...formData,
        neighborhoods: finalNeighborhoods
      };
      delete submitData.other_neighborhood; // Remove temporary field

      const response = await apiClient.post('/profiles/job-seeker', submitData);
      onProfileCreated(response.data);
    } catch (err) {
      alert(err.response?.data?.detail || 'Erreur lors de la création du profil');
    } finally {
      setLoading(false);
    }
  };

  const toggleArrayValue = (array, value, field) => {
    const newArray = array.includes(value)
      ? array.filter(item => item !== value)
      : [...array, value];
    
    setFormData({ ...formData, [field]: newArray });
  };

  const handleNeighborhoodChange = (neighborhood) => {
    toggleArrayValue(formData.neighborhoods, neighborhood, 'neighborhoods');
    
    // Clear other_neighborhood if "Autre" is unchecked
    if (neighborhood === 'Autre' && formData.neighborhoods.includes('Autre')) {
      setFormData({ ...formData, other_neighborhood: '' });
    }
  };

  // Check if "Autre" is selected to show custom input
  const showOtherNeighborhoodInput = formData.neighborhoods.includes('Autre');

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Card>
          <CardHeader>
            <CardTitle className="text-2xl">{t('createProfile')}</CardTitle>
            <CardDescription>
              {t('profileDescription')}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-6">
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="first_name">{t('firstName')} *</Label>
                  <Input
                    id="first_name"
                    value={formData.first_name}
                    onChange={(e) => setFormData({...formData, first_name: e.target.value})}
                    required
                  />
                </div>
                
                <div>
                  <Label htmlFor="last_name">{t('lastName')} *</Label>
                  <Input
                    id="last_name"
                    value={formData.last_name}
                    onChange={(e) => setFormData({...formData, last_name: e.target.value})}
                    required
                  />
                </div>
              </div>

              <div>
                <Label htmlFor="phone">{t('phone')}</Label>
                <Input
                  id="phone"
                  type="tel"
                  value={formData.phone}
                  onChange={(e) => setFormData({...formData, phone: e.target.value})}
                  placeholder="(514) 123-4567"
                />
              </div>

              <div>
                <div className="flex items-center justify-between mb-2">
                  <Label>{t('neighborhoods')}</Label>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={detectLocation}
                    disabled={locationState.detecting}
                    className="text-xs"
                  >
                    {locationState.detecting ? (
                      <>
                        <div className="animate-spin rounded-full h-3 w-3 border-b-2 border-blue-600 mr-1"></div>
                        {language === 'fr' ? 'Détection...' : 'Detecting...'}
                      </>
                    ) : (
                      <>
                        <MapPin className="h-3 w-3 mr-1" />
                        {language === 'fr' ? 'Détecter ma position' : 'Detect my location'}
                      </>
                    )}
                  </Button>
                </div>

                {/* Location status messages */}
                {locationState.detected && locationState.detectedNeighborhood && (
                  <div className="mb-2 p-2 bg-green-50 border border-green-200 rounded text-sm">
                    <div className="flex items-center text-green-800">
                      <MapPin className="h-4 w-4 mr-1" />
                      {language === 'fr' 
                        ? `Quartier détecté: ${locationState.detectedNeighborhood}` 
                        : `Detected area: ${locationState.detectedNeighborhood}`
                      }
                    </div>
                  </div>
                )}

                {locationState.error && (
                  <div className="mb-2 p-2 bg-yellow-50 border border-yellow-200 rounded text-sm">
                    <div className="text-yellow-800">
                      ⚠️ {locationState.error}
                    </div>
                    <div className="text-xs text-yellow-700 mt-1">
                      {language === 'fr' 
                        ? 'Vous pouvez sélectionner manuellement votre quartier ci-dessous.' 
                        : 'You can manually select your area below.'
                      }
                    </div>
                  </div>
                )}

                <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mt-2">
                  {staticData.neighborhoods.map((neighborhood) => (
                    <div key={neighborhood} className="flex items-center space-x-2">
                      <Checkbox
                        id={`neighborhood-${neighborhood}`}
                        checked={formData.neighborhoods.includes(neighborhood)}
                        onCheckedChange={() => handleNeighborhoodChange(neighborhood)}
                      />
                      <Label htmlFor={`neighborhood-${neighborhood}`} className="text-sm">
                        {neighborhood === 'Autre' ? t('otherNeighborhood') : neighborhood}
                      </Label>
                    </div>
                  ))}
                </div>

                {/* Custom neighborhood input */}
                {showOtherNeighborhoodInput && (
                  <div className="mt-4">
                    <Label htmlFor="other_neighborhood">{t('specifyOtherNeighborhood')}</Label>
                    <Input
                      id="other_neighborhood"
                      value={formData.other_neighborhood}
                      onChange={(e) => setFormData({...formData, other_neighborhood: e.target.value})}
                      placeholder={t('otherNeighborhoodPlaceholder')}
                      className="mt-2"
                    />
                  </div>
                )}
              </div>

              <div>
                <Label>{t('yourSoftSkills')}</Label>
                <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mt-2">
                  {staticData.softSkills.map((skill) => (
                    <div key={skill.value} className="flex items-center space-x-2">
                      <Checkbox
                        id={`skill-${skill.value}`}
                        checked={formData.soft_skills.includes(skill.value)}
                        onCheckedChange={() => toggleArrayValue(formData.soft_skills, skill.value, 'soft_skills')}
                      />
                      <Label htmlFor={`skill-${skill.value}`} className="text-sm">
                        {language === 'fr' ? skill.label_fr : skill.label_en}
                      </Label>
                    </div>
                  ))}
                </div>
              </div>

              {/* Experiences Section */}
              <div>
                <div className="flex items-center justify-between mb-2">
                  <Label>{t('myExperiences')}</Label>
                  <Button
                    type="button"
                    variant="outline"
                    size="sm"
                    onClick={addExperience}
                    className="text-xs"
                  >
                    <Star className="h-3 w-3 mr-1" />
                    {t('addExperience')}
                  </Button>
                </div>
                <p className="text-sm text-gray-600 mb-4">{t('experiencesDescription')}</p>

                {formData.experiences.length === 0 ? (
                  <div className="text-center py-8 border-2 border-dashed border-gray-200 rounded-lg">
                    <Star className="h-8 w-8 text-gray-400 mx-auto mb-2" />
                    <p className="text-gray-500 text-sm mb-2">
                      {language === 'fr' ? 'Aucune expérience ajoutée' : 'No experiences added yet'}
                    </p>
                    <Button
                      type="button"
                      variant="ghost"
                      size="sm"
                      onClick={addExperience}
                      className="text-blue-600"
                    >
                      {t('addExperience')}
                    </Button>
                  </div>
                ) : (
                  <div className="space-y-4">
                    {formData.experiences.map((experience, index) => (
                      <Card key={experience.id} className="p-4 border border-gray-200">
                        <div className="flex justify-between items-start mb-3">
                          <h4 className="font-medium text-gray-900">
                            {language === 'fr' ? `Expérience ${index + 1}` : `Experience ${index + 1}`}
                          </h4>
                          <Button
                            type="button"
                            variant="ghost"
                            size="sm"
                            onClick={() => removeExperience(experience.id)}
                            className="text-red-600 hover:text-red-700 h-6 w-6 p-0"
                          >
                            ×
                          </Button>
                        </div>

                        <div className="grid md:grid-cols-2 gap-3">
                          <div>
                            <Label htmlFor={`exp-title-${experience.id}`}>
                              {t('experienceTitle')} *
                            </Label>
                            <Input
                              id={`exp-title-${experience.id}`}
                              value={experience.title}
                              onChange={(e) => updateExperience(experience.id, 'title', e.target.value)}
                              placeholder={t('experienceTitlePlaceholder')}
                              className="mt-1"
                            />
                          </div>

                          <div>
                            <Label htmlFor={`exp-type-${experience.id}`}>
                              {t('experienceType')}
                            </Label>
                            <Select
                              value={experience.type}
                              onValueChange={(value) => updateExperience(experience.id, 'type', value)}
                            >
                              <SelectTrigger className="mt-1">
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                {experienceTypes.map((type) => (
                                  <SelectItem key={type.value} value={type.value}>
                                    {type.label}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          </div>
                        </div>

                        <div className="mt-3">
                          <Label htmlFor={`exp-time-${experience.id}`}>
                            {t('experienceTime')}
                          </Label>
                          <Input
                            id={`exp-time-${experience.id}`}
                            value={experience.time_period}
                            onChange={(e) => updateExperience(experience.id, 'time_period', e.target.value)}
                            placeholder={t('experienceTimePlaceholder')}
                            className="mt-1"
                          />
                        </div>

                        <div className="mt-3">
                          <Label htmlFor={`exp-desc-${experience.id}`}>
                            {t('experienceDescription')} *
                          </Label>
                          <Textarea
                            id={`exp-desc-${experience.id}`}
                            value={experience.description}
                            onChange={(e) => updateExperience(experience.id, 'description', e.target.value)}
                            placeholder={t('experienceDescriptionPlaceholder')}
                            rows={3}
                            className="mt-1"
                          />
                        </div>
                      </Card>
                    ))}
                  </div>
                )}
              </div>

              <div>
                <Label htmlFor="motivation_text">{t('motivation')}</Label>
                <Textarea
                  id="motivation_text"
                  value={formData.motivation_text}
                  onChange={(e) => setFormData({...formData, motivation_text: e.target.value})}
                  placeholder={t('motivationPlaceholder')}
                  rows={3}
                />
              </div>

              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <Label>{t('availability')}</Label>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-2">
                    {availabilityDays.map((day) => (
                      <div key={day.value} className="flex items-center space-x-2">
                        <Checkbox
                          id={`day-${day.value}`}
                          checked={formData.availability_days.includes(day.value)}
                          onCheckedChange={() => toggleArrayValue(formData.availability_days, day.value, 'availability_days')}
                        />
                        <Label htmlFor={`day-${day.value}`} className="text-sm">
                          {day.label}
                        </Label>
                      </div>
                    ))}
                  </div>
                </div>

                <div>
                  <Label htmlFor="availability_hours">{t('preferredHours')}</Label>
                  <Select 
                    value={formData.availability_hours} 
                    onValueChange={(value) => setFormData({...formData, availability_hours: value})}
                  >
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder={t('preferredHours')} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="morning">{t('morning')}</SelectItem>
                      <SelectItem value="afternoon">{t('afternoon')}</SelectItem>
                      <SelectItem value="evening">{t('evening')}</SelectItem>
                      <SelectItem value="flexible">{t('flexible')}</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              {/* Work Time Preference - NEW SECTION */}
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="work_time_preference">{t('workTimePreference')}</Label>
                  <Select 
                    value={formData.work_time_preference} 
                    onValueChange={(value) => setFormData({...formData, work_time_preference: value})}
                  >
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder={t('workTimePreference')} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="student">{t('student')}</SelectItem>
                      <SelectItem value="partTime">{t('partTime')}</SelectItem>
                      <SelectItem value="fullTime">{t('fullTime')}</SelectItem>
                      <SelectItem value="weekend">{t('weekend')}</SelectItem>
                      <SelectItem value="evenings">{t('evenings')}</SelectItem>
                      <SelectItem value="casual">{t('casual')}</SelectItem>
                      <SelectItem value="summer">{t('summer')}</SelectItem>
                      <SelectItem value="flexibleHours">{t('flexibleHours')}</SelectItem>
                    </SelectContent>
                  </Select>
                  <p className="text-xs text-gray-500 mt-1">
                    {language === 'fr' 
                      ? 'Choisissez le type d\'horaire qui convient à votre situation' 
                      : 'Choose the work schedule that fits your situation'
                    }
                  </p>
                </div>

                {/* Start Date Availability - NEW SECTION */}
                <div>
                  <Label htmlFor="start_date_availability">{t('startDateAvailability')}</Label>
                  <Select 
                    value={formData.start_date_availability} 
                    onValueChange={(value) => setFormData({...formData, start_date_availability: value})}
                  >
                    <SelectTrigger className="mt-2">
                      <SelectValue placeholder={t('startDateAvailability')} />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="immediately">{t('immediately')}</SelectItem>
                      <SelectItem value="oneWeek">{t('oneWeek')}</SelectItem>
                      <SelectItem value="twoWeeks">{t('twoWeeks')}</SelectItem>
                      <SelectItem value="oneMonth">{t('oneMonth')}</SelectItem>
                      <SelectItem value="afterSchool">{t('afterSchool')}</SelectItem>
                      <SelectItem value="specificDate">{t('specificDate')}</SelectItem>
                      <SelectItem value="flexible">{t('flexible')}</SelectItem>
                    </SelectContent>
                  </Select>
                  <p className="text-xs text-gray-500 mt-1">
                    {language === 'fr' 
                      ? 'Indiquez quand vous pouvez commencer à travailler' 
                      : 'Indicate when you can start working'
                    }
                  </p>
                </div>
              </div>

              <Button type="submit" className="w-full" disabled={loading}>
                {loading ? `${t('loading')}` : t('createMyProfile')}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

const EmployerDashboard = () => {
  const { t, language } = useLanguage();
  const [profile, setProfile] = useState(null);
  const [applications, setApplications] = useState([]);
  const [recommendedCandidates, setRecommendedCandidates] = useState([]);
  const [stats, setStats] = useState({});
  const [loading, setLoading] = useState(true);
  const [loadingRecommendations, setLoadingRecommendations] = useState(false);
  const [showRecommendations, setShowRecommendations] = useState(true);
  const [selectedStatus, setSelectedStatus] = useState('all');
  const [selectedJobForRecommendations, setSelectedJobForRecommendations] = useState(null);
  const [employerJobs, setEmployerJobs] = useState([]);
  const [applicationStatuses, setApplicationStatuses] = useState([]);

  useEffect(() => {
    loadProfile();
    loadApplicationStatuses();
  }, []);

  useEffect(() => {
    if (profile) {
      loadApplications();
      loadStats();
      loadEmployerJobs();
    }
  }, [profile, selectedStatus]);

  useEffect(() => {
    if (selectedJobForRecommendations) {
      loadCandidateRecommendations();
    }
  }, [selectedJobForRecommendations]);

  const loadProfile = async () => {
    try {
      const response = await apiClient.get('/profiles/employer');
      setProfile(response.data);
    } catch (err) {
      if (err.response?.status !== 404) {
        console.error('Error loading profile:', err);
      }
    }
  };

  const loadEmployerJobs = async () => {
    try {
      const response = await apiClient.get('/jobs/my-jobs');
      setEmployerJobs(response.data);
      
      // Auto-select first job for recommendations
      if (response.data.length > 0 && !selectedJobForRecommendations) {
        setSelectedJobForRecommendations(response.data[0].id);
      }
    } catch (err) {
      console.error('Error loading employer jobs:', err);
    }
  };

  const loadCandidateRecommendations = async () => {
    if (!selectedJobForRecommendations) return;
    
    setLoadingRecommendations(true);
    try {
      const response = await apiClient.get(`/matching/suggestions/candidates/${selectedJobForRecommendations}?limit=8`);
      setRecommendedCandidates(response.data);
    } catch (err) {
      console.error('Error loading candidate recommendations:', err);
    } finally {
      setLoadingRecommendations(false);
    }
  };

  const loadApplicationStatuses = async () => {
    try {
      const response = await apiClient.get('/data/application-statuses');
      setApplicationStatuses(response.data);
    } catch (err) {
      console.error('Error loading application statuses:', err);
    }
  };

  const loadApplications = async () => {
    setLoading(true);
    try {
      const response = await apiClient.get('/applications/employer');
      let filteredApplications = response.data;
      
      if (selectedStatus !== 'all') {
        filteredApplications = response.data.filter(app => app.status === selectedStatus);
      }
      
      setApplications(filteredApplications);
    } catch (err) {
      console.error('Error loading applications:', err);
    } finally {
      setLoading(false);
    }
  };

  const loadStats = async () => {
    try {
      const response = await apiClient.get('/applications/stats');
      setStats(response.data);
    } catch (err) {
      console.error('Error loading stats:', err);
    }
  };

  const updateApplicationStatus = async (applicationId, newStatus) => {
    try {
      await apiClient.put(`/applications/${applicationId}/status`, { status: newStatus });
      loadApplications(); // Refresh applications
      loadStats(); // Refresh stats
    } catch (err) {
      alert(err.response?.data?.detail || 'Erreur lors de la mise à jour');
    }
  };

  const inviteCandidate = async (candidateInfo) => {
    if (!selectedJobForRecommendations) return;
    
    try {
      // Create a pre-filled application for the recommended candidate
      const selectedJob = employerJobs.find(job => job.id === selectedJobForRecommendations);
      const inviteMessage = language === 'fr' 
        ? `Bonjour ${candidateInfo.candidate_name}, nous avons examiné votre profil et pensons que vous pourriez être un excellent candidat pour notre poste de ${selectedJob?.title}. Nous vous invitons à postuler !`
        : `Hello ${candidateInfo.candidate_name}, we reviewed your profile and think you could be an excellent candidate for our ${selectedJob?.title} position. We invite you to apply!`;
      
      // In a real system, this would send an invitation notification
      alert(language === 'fr' 
        ? `Invitation envoyée à ${candidateInfo.candidate_name}!` 
        : `Invitation sent to ${candidateInfo.candidate_name}!`
      );
      
      // Refresh recommendations to show updated status
      loadCandidateRecommendations();
    } catch (err) {
      alert(err.response?.data?.detail || (language === 'fr' ? 'Erreur lors de l\'envoi de l\'invitation' : 'Error sending invitation'));
    }
  };

  const getCompatibilityColor = (percentage) => {
    if (percentage >= 80) return 'text-green-600';
    if (percentage >= 60) return 'text-blue-600';
    if (percentage >= 40) return 'text-yellow-600';
    return 'text-gray-600';
  };

  const getCompatibilityBadgeColor = (percentage) => {
    if (percentage >= 80) return 'bg-green-100 text-green-800 border-green-200';
    if (percentage >= 60) return 'bg-blue-100 text-blue-800 border-blue-200';
    if (percentage >= 40) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    return 'bg-gray-100 text-gray-800 border-gray-200';
  };

  const getStatusBadgeColor = (status) => {
    const statusInfo = applicationStatuses.find(s => s.value === status);
    if (!statusInfo) return 'secondary';
    
    const colorMap = {
      gray: 'secondary',
      blue: 'default',
      yellow: 'outline',
      green: 'default',
      red: 'destructive'
    };
    return colorMap[statusInfo.color] || 'secondary';
  };

  const getStatusLabel = (status) => {
    const statusInfo = applicationStatuses.find(s => s.value === status);
    return statusInfo ? (language === 'fr' ? statusInfo.label_fr : statusInfo.label_en) : status;
  };

  if (!profile) {
    return <EmployerProfileForm onProfileCreated={setProfile} />;
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h2 className="text-3xl font-bold text-gray-900 mb-2">
            {t('employerDashboard')} - {profile.company_name}
          </h2>
          <p className="text-gray-600">
            {language === 'fr' 
              ? 'Gérez vos candidatures et trouvez les meilleurs talents pour votre équipe'
              : 'Manage your applications and find the best talents for your team'
            }
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-2 md:grid-cols-6 gap-4 mb-8">
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{stats.total || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'Total' : 'Total'}
              </div>
            </div>
          </Card>
          
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-gray-600">{stats.pending || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'En attente' : 'Pending'}
              </div>
            </div>
          </Card>
          
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-blue-600">{stats.reviewed || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'Examiné' : 'Reviewed'}
              </div>
            </div>
          </Card>
          
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-yellow-600">{stats.contacted || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'Contacté' : 'Contacted'}
              </div>
            </div>
          </Card>
          
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-green-600">{stats.accepted || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'Accepté' : 'Accepted'}
              </div>
            </div>
          </Card>
          
          <Card className="p-4">
            <div className="text-center">
              <div className="text-2xl font-bold text-red-600">{stats.rejected || 0}</div>
              <div className="text-sm text-gray-600">
                {language === 'fr' ? 'Refusé' : 'Rejected'}
              </div>
            </div>
          </Card>
        </div>

        {/* Recommended Candidates Section */}
        {showRecommendations && employerJobs.length > 0 && (
          <Card className="mb-8 border-purple-200 bg-gradient-to-r from-purple-50 to-pink-50">
            <CardHeader>
              <div className="flex items-center justify-between">
                <CardTitle className="flex items-center text-purple-900">
                  <Star className="h-5 w-5 mr-2 text-yellow-500" />
                  {language === 'fr' ? '🎯 Candidats recommandés' : '🎯 Recommended Candidates'}
                </CardTitle>
                <Button 
                  variant="ghost" 
                  size="sm"
                  onClick={() => setShowRecommendations(false)}
                  className="text-purple-700 hover:text-purple-900"
                >
                  ×
                </Button>
              </div>
              <CardDescription className="text-purple-700">
                {language === 'fr' 
                  ? 'Ces candidats correspondent parfaitement aux exigences de vos postes'
                  : 'These candidates perfectly match your job requirements'
                }
              </CardDescription>
              
              {/* Job Selection for Recommendations */}
              <div className="flex items-center space-x-4 pt-2">
                <Label className="text-purple-800">
                  {language === 'fr' ? 'Voir les candidats pour:' : 'View candidates for:'}
                </Label>
                <Select 
                  value={selectedJobForRecommendations || ''} 
                  onValueChange={setSelectedJobForRecommendations}
                >
                  <SelectTrigger className="w-64 bg-white border-purple-300">
                    <SelectValue placeholder={language === 'fr' ? 'Sélectionnez un emploi' : 'Select a job'} />
                  </SelectTrigger>
                  <SelectContent>
                    {employerJobs.map((job) => (
                      <SelectItem key={job.id} value={job.id}>
                        {job.title} - {job.neighborhood}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>
            </CardHeader>
            <CardContent>
              {loadingRecommendations ? (
                <div className="text-center py-4">
                  <div className="text-purple-700">
                    {language === 'fr' ? 'Analyse des meilleurs candidats...' : 'Analyzing best candidates...'}
                  </div>
                </div>
              ) : !selectedJobForRecommendations ? (
                <div className="text-center py-4">
                  <Briefcase className="h-8 w-8 text-purple-400 mx-auto mb-2" />
                  <p className="text-purple-700">
                    {language === 'fr' 
                      ? 'Sélectionnez un emploi pour voir les candidats recommandés' 
                      : 'Select a job to see recommended candidates'
                    }
                  </p>
                </div>
              ) : recommendedCandidates.length === 0 ? (
                <div className="text-center py-4">
                  <User className="h-8 w-8 text-purple-400 mx-auto mb-2" />
                  <p className="text-purple-700">
                    {language === 'fr' 
                      ? 'Aucun candidat recommandé pour ce poste' 
                      : 'No recommended candidates for this position'
                    }
                  </p>
                </div>
              ) : (
                <div className="grid gap-4">
                  {recommendedCandidates.map((candidate) => (
                    <Card key={candidate.job_seeker_id} className="border border-purple-200 hover:shadow-md transition-shadow bg-white">
                      <CardContent className="p-4">
                        <div className="flex justify-between items-start mb-3">
                          <div className="flex-1">
                            <h3 className="font-semibold text-gray-900 mb-1 flex items-center">
                              <User className="h-4 w-4 mr-1" />
                              {candidate.candidate_name}
                            </h3>
                            <div className="flex items-center text-sm text-gray-600 mb-2">
                              {candidate.candidate_phone && (
                                <>
                                  <Phone className="h-3 w-3 mr-1" />
                                  {candidate.candidate_phone}
                                </>
                              )}
                              {candidate.candidate_neighborhoods && candidate.candidate_neighborhoods.length > 0 && (
                                <>
                                  <MapPin className="h-3 w-3 ml-3 mr-1" />
                                  {candidate.candidate_neighborhoods.slice(0, 2).join(', ')}
                                  {candidate.candidate_neighborhoods.length > 2 && ` +${candidate.candidate_neighborhoods.length - 2}`}
                                </>
                              )}
                            </div>
                          </div>
                          <div className="flex items-center space-x-2">
                            <div className={`px-3 py-1 rounded-full text-sm font-medium border ${getCompatibilityBadgeColor(candidate.match_percentage)}`}>
                              {candidate.match_percentage}% {language === 'fr' ? 'compatible' : 'match'}
                            </div>
                          </div>
                        </div>

                        {/* Compatibility Breakdown */}
                        <div className="grid grid-cols-3 gap-2 mb-3 text-xs">
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(candidate.score_breakdown?.geographic * 100)}`}>
                              {Math.round((candidate.score_breakdown?.geographic || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Localisation' : 'Location'}
                            </div>
                          </div>
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(candidate.score_breakdown?.soft_skills * 100)}`}>
                              {Math.round((candidate.score_breakdown?.soft_skills || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Qualités' : 'Skills'}
                            </div>
                          </div>
                          <div className="text-center">
                            <div className={`font-medium ${getCompatibilityColor(candidate.score_breakdown?.availability * 100)}`}>
                              {Math.round((candidate.score_breakdown?.availability || 0) * 100)}%
                            </div>
                            <div className="text-gray-500">
                              {language === 'fr' ? 'Disponibilité' : 'Availability'}
                            </div>
                          </div>
                        </div>

                        {/* Recommendation Reason */}
                        {candidate.recommendation_reason && (
                          <div className="bg-purple-50 border border-purple-200 rounded p-2 mb-3">
                            <p className="text-xs text-purple-800">
                              <Star className="h-3 w-3 inline mr-1" />
                              {candidate.recommendation_reason}
                            </p>
                          </div>
                        )}

                        {/* Candidate Highlights */}
                        <div className="grid md:grid-cols-2 gap-3 mb-3 text-sm">
                          {/* Soft Skills */}
                          {candidate.candidate_soft_skills && candidate.candidate_soft_skills.length > 0 && (
                            <div>
                              <span className="text-gray-600 font-medium">
                                {language === 'fr' ? 'Qualités:' : 'Skills:'}
                              </span>
                              <div className="flex flex-wrap gap-1 mt-1">
                                {candidate.candidate_soft_skills.slice(0, 3).map((skill, idx) => (
                                  <Badge key={idx} variant="secondary" className="text-xs">
                                    {skill}
                                  </Badge>
                                ))}
                                {candidate.candidate_soft_skills.length > 3 && (
                                  <Badge variant="outline" className="text-xs">
                                    +{candidate.candidate_soft_skills.length - 3}
                                  </Badge>
                                )}
                              </div>
                            </div>
                          )}

                          {/* Availability */}
                          <div>
                            <span className="text-gray-600 font-medium">
                              {language === 'fr' ? 'Disponibilité:' : 'Availability:'}
                            </span>
                            <div className="text-xs text-gray-700 mt-1">
                              {candidate.candidate_availability_days && candidate.candidate_availability_days.length > 0 && (
                                <div>{candidate.candidate_availability_days.slice(0, 3).join(', ')}</div>
                              )}
                              {candidate.candidate_work_time_preference && (
                                <div>{candidate.candidate_work_time_preference}</div>
                              )}
                            </div>
                          </div>
                        </div>

                        {/* Motivation Preview */}
                        {candidate.candidate_motivation && (
                          <div className="mb-3">
                            <span className="text-gray-600 font-medium text-sm">
                              {language === 'fr' ? 'Motivation:' : 'Motivation:'}
                            </span>
                            <p className="text-xs text-gray-700 bg-gray-50 p-2 rounded mt-1">
                              "{candidate.candidate_motivation.substring(0, 120)}..."
                            </p>
                          </div>
                        )}

                        <div className="flex justify-between items-center pt-3 border-t">
                          <div className="flex space-x-2">
                            {candidate.candidate_experiences && candidate.candidate_experiences.length > 0 && (
                              <Badge variant="outline" className="text-xs">
                                📚 {candidate.candidate_experiences.length} {language === 'fr' ? 'expériences' : 'experiences'}
                              </Badge>
                            )}
                            {candidate.candidate_start_date_availability && (
                              <Badge variant="outline" className="text-xs">
                                📅 {candidate.candidate_start_date_availability}
                              </Badge>
                            )}
                          </div>
                          <div className="flex space-x-2">
                            {candidate.candidate_phone && (
                              <Button 
                                size="sm"
                                variant="outline"
                                onClick={() => window.open(`tel:${candidate.candidate_phone}`)}
                                className="text-purple-600 border-purple-300 hover:bg-purple-50"
                              >
                                <Phone className="h-3 w-3 mr-1" />
                                {language === 'fr' ? 'Appeler' : 'Call'}
                              </Button>
                            )}
                            <Button 
                              size="sm"
                              onClick={() => inviteCandidate(candidate)}
                              className="bg-purple-600 hover:bg-purple-700"
                            >
                              <Mail className="h-3 w-3 mr-1" />
                              {language === 'fr' ? 'Inviter' : 'Invite'}
                            </Button>
                          </div>
                        </div>
                      </CardContent>
                    </Card>
                  ))}
                  
                  <div className="text-center pt-2">
                    <Button 
                      variant="outline" 
                      size="sm"
                      onClick={loadCandidateRecommendations}
                      className="text-purple-600 border-purple-300 hover:bg-purple-50"
                    >
                      {language === 'fr' ? '🔄 Actualiser les recommandations' : '🔄 Refresh Recommendations'}
                    </Button>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Filter Section */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center">
              <User className="h-5 w-5 mr-2" />
              {language === 'fr' ? 'Candidatures reçues' : 'Received Applications'}
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex items-center space-x-4">
              <Label htmlFor="status-filter">
                {language === 'fr' ? 'Filtrer par statut:' : 'Filter by status:'}
              </Label>
              <Select value={selectedStatus} onValueChange={setSelectedStatus}>
                <SelectTrigger className="w-48">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="all">
                    {language === 'fr' ? 'Tous les statuts' : 'All statuses'}
                  </SelectItem>
                  {applicationStatuses.map((status) => (
                    <SelectItem key={status.value} value={status.value}>
                      {language === 'fr' ? status.label_fr : status.label_en}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        {/* Applications List */}
        {loading ? (
          <div className="text-center py-8">
            <div className="text-gray-600">
              {language === 'fr' ? 'Chargement des candidatures...' : 'Loading applications...'}
            </div>
          </div>
        ) : applications.length === 0 ? (
          <Card>
            <CardContent className="text-center py-12">
              <User className="h-16 w-16 text-gray-400 mx-auto mb-4" />
              <p className="text-gray-600 text-lg mb-2">
                {language === 'fr' ? 'Aucune candidature trouvée' : 'No applications found'}
              </p>
              <p className="text-gray-500">
                {selectedStatus === 'all' 
                  ? (language === 'fr' ? 'Aucun candidat n\'a encore postulé pour vos offres' : 'No candidates have applied to your job offers yet')
                  : (language === 'fr' ? `Aucune candidature avec le statut "${getStatusLabel(selectedStatus)}"` : `No applications with status "${getStatusLabel(selectedStatus)}"`)
                }
              </p>
            </CardContent>
          </Card>
        ) : (
          <div className="space-y-6">
            {applications.map((application) => (
              <Card key={application.id} className="hover:shadow-lg transition-shadow">
                <CardHeader>
                  <div className="flex justify-between items-start">
                    <div>
                      <CardTitle className="text-xl text-gray-900 flex items-center">
                        <User className="h-5 w-5 mr-2" />
                        {application.candidate_name}
                      </CardTitle>
                      <CardDescription className="flex items-center mt-2">
                        <Briefcase className="h-4 w-4 mr-1" />
                        {application.job_title}
                        <MapPin className="h-4 w-4 ml-4 mr-1" />
                        {application.job_neighborhood}
                      </CardDescription>
                    </div>
                    <div className="flex items-center space-x-2">
                      <Badge variant={getStatusBadgeColor(application.status)}>
                        {getStatusLabel(application.status)}
                      </Badge>
                      <div className="text-sm text-gray-500">
                        {new Date(application.applied_at).toLocaleDateString(language === 'fr' ? 'fr-FR' : 'en-US')}
                      </div>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  {/* Candidate Information */}
                  <div className="grid md:grid-cols-2 gap-6 mb-6">
                    {/* Contact & Location */}
                    <div>
                      <h4 className="font-medium text-gray-900 mb-3 flex items-center">
                        <Phone className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Contact & Localisation' : 'Contact & Location'}
                      </h4>
                      <div className="space-y-2 text-sm">
                        {application.candidate_phone && (
                          <div className="flex items-center">
                            <Phone className="h-3 w-3 mr-2 text-gray-400" />
                            <a href={`tel:${application.candidate_phone}`} className="text-blue-600 hover:underline">
                              {application.candidate_phone}
                            </a>
                          </div>
                        )}
                        {application.candidate_neighborhoods && application.candidate_neighborhoods.length > 0 && (
                          <div className="flex items-start">
                            <MapPin className="h-3 w-3 mr-2 text-gray-400 mt-0.5" />
                            <div className="flex flex-wrap gap-1">
                              {application.candidate_neighborhoods.slice(0, 3).map((neighborhood, idx) => (
                                <Badge key={idx} variant="outline" className="text-xs">
                                  {neighborhood}
                                </Badge>
                              ))}
                              {application.candidate_neighborhoods.length > 3 && (
                                <Badge variant="outline" className="text-xs">
                                  +{application.candidate_neighborhoods.length - 3}
                                </Badge>
                              )}
                            </div>
                          </div>
                        )}
                      </div>
                    </div>

                    {/* Availability */}
                    <div>
                      <h4 className="font-medium text-gray-900 mb-3 flex items-center">
                        <Clock className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Disponibilité' : 'Availability'}
                      </h4>
                      <div className="space-y-2 text-sm">
                        {application.candidate_availability_days && application.candidate_availability_days.length > 0 && (
                          <div>
                            <span className="text-gray-600">
                              {language === 'fr' ? 'Jours: ' : 'Days: '}
                            </span>
                            <span>{application.candidate_availability_days.join(', ')}</span>
                          </div>
                        )}
                        {application.candidate_availability_hours && (
                          <div>
                            <span className="text-gray-600">
                              {language === 'fr' ? 'Horaires: ' : 'Hours: '}
                            </span>
                            <span>{application.candidate_availability_hours}</span>
                          </div>
                        )}
                        {application.candidate_work_time_preference && (
                          <div>
                            <span className="text-gray-600">
                              {language === 'fr' ? 'Préférence: ' : 'Preference: '}
                            </span>
                            <span>{application.candidate_work_time_preference}</span>
                          </div>
                        )}
                        {application.candidate_start_date_availability && (
                          <div>
                            <span className="text-gray-600">
                              {language === 'fr' ? 'Début: ' : 'Start: '}
                            </span>
                            <span>{application.candidate_start_date_availability}</span>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>

                  {/* Soft Skills */}
                  {application.candidate_soft_skills && application.candidate_soft_skills.length > 0 && (
                    <div className="mb-4">
                      <h4 className="font-medium text-gray-900 mb-2 flex items-center">
                        <Star className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Qualités personnelles' : 'Soft Skills'}
                      </h4>
                      <div className="flex flex-wrap gap-2">
                        {application.candidate_soft_skills.map((skill, idx) => (
                          <Badge key={idx} variant="secondary" className="text-xs">
                            {skill}
                          </Badge>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Motivation */}
                  {application.candidate_motivation && (
                    <div className="mb-4">
                      <h4 className="font-medium text-gray-900 mb-2 flex items-center">
                        <Heart className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Motivation' : 'Motivation'}
                      </h4>
                      <p className="text-sm text-gray-700 bg-gray-50 p-3 rounded-lg">
                        "{application.candidate_motivation}"
                      </p>
                    </div>
                  )}

                  {/* Experiences */}
                  {application.candidate_experiences && application.candidate_experiences.length > 0 && (
                    <div className="mb-6">
                      <h4 className="font-medium text-gray-900 mb-2 flex items-center">
                        <Star className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Expériences' : 'Experiences'}
                      </h4>
                      <div className="space-y-3">
                        {application.candidate_experiences.slice(0, 2).map((exp, idx) => (
                          <div key={idx} className="bg-gray-50 p-3 rounded-lg">
                            <div className="flex items-center justify-between mb-1">
                              <h5 className="font-medium text-sm">{exp.title}</h5>
                              <Badge variant="outline" className="text-xs">{exp.type}</Badge>
                            </div>
                            {exp.description && (
                              <p className="text-xs text-gray-600">{exp.description.substring(0, 100)}...</p>
                            )}
                            {exp.time_period && (
                              <p className="text-xs text-gray-500 mt-1">{exp.time_period}</p>
                            )}
                          </div>
                        ))}
                        {application.candidate_experiences.length > 2 && (
                          <div className="text-center">
                            <Badge variant="outline" className="text-xs">
                              +{application.candidate_experiences.length - 2} {language === 'fr' ? 'autres expériences' : 'more experiences'}
                            </Badge>
                          </div>
                        )}
                      </div>
                    </div>
                  )}

                  {/* Application Message */}
                  {application.message && (
                    <div className="mb-6">
                      <h4 className="font-medium text-gray-900 mb-2">
                        {language === 'fr' ? 'Message de candidature' : 'Application Message'}
                      </h4>
                      <p className="text-sm text-gray-700 bg-blue-50 p-3 rounded-lg border border-blue-200">
                        "{application.message}"
                      </p>
                    </div>
                  )}

                  {/* Action Buttons */}
                  <div className="flex flex-wrap gap-2 pt-4 border-t">
                    {application.status === 'pending' && (
                      <>
                        <Button
                          size="sm"
                          onClick={() => updateApplicationStatus(application.id, 'reviewed')}
                          className="bg-blue-600 hover:bg-blue-700"
                        >
                          <Eye className="h-4 w-4 mr-1" />
                          {language === 'fr' ? 'Marquer comme examiné' : 'Mark as Reviewed'}
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => updateApplicationStatus(application.id, 'contacted')}
                        >
                          <Phone className="h-4 w-4 mr-1" />
                          {language === 'fr' ? 'Contacter' : 'Contact'}
                        </Button>
                      </>
                    )}
                    
                    {(application.status === 'reviewed' || application.status === 'contacted') && (
                      <>
                        <Button
                          size="sm"
                          onClick={() => updateApplicationStatus(application.id, 'accepted')}
                          className="bg-green-600 hover:bg-green-700"
                        >
                          <User className="h-4 w-4 mr-1" />
                          {language === 'fr' ? 'Accepter' : 'Accept'}
                        </Button>
                        <Button
                          size="sm"
                          variant="outline"
                          onClick={() => updateApplicationStatus(application.id, 'rejected')}
                          className="border-red-300 text-red-600 hover:bg-red-50"
                        >
                          {language === 'fr' ? 'Refuser' : 'Reject'}
                        </Button>
                      </>
                    )}

                    {application.candidate_phone && (
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => window.open(`tel:${application.candidate_phone}`)}
                      >
                        <Phone className="h-4 w-4 mr-1" />
                        {language === 'fr' ? 'Appeler' : 'Call'}
                      </Button>
                    )}
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

const EmployerProfileForm = ({ onProfileCreated }) => {
  const { t, language } = useLanguage();
  const [formData, setFormData] = useState({
    company_name: '',
    contact_person: '',
    address: '',
    phone: '',
    description: '',
    company_culture: '',
    work_environment: '',
    benefits_offered: '',
    company_size: '',
    industry_sector: '',
    languages_required: [],
    dress_code: '',
    training_provided: ''
  });
  const [loading, setLoading] = useState(false);
  const [staticData, setStaticData] = useState({
    companySizes: [],
    industrySectors: [],
    languages: []
  });

  useEffect(() => {
    loadStaticData();
  }, []);

  const loadStaticData = async () => {
    try {
      const [companySizes, industrySectors, languages] = await Promise.all([
        apiClient.get('/data/company-sizes'),
        apiClient.get('/data/industry-sectors'),
        apiClient.get('/data/languages')
      ]);
      
      setStaticData({
        companySizes: companySizes.data,
        industrySectors: industrySectors.data,
        languages: languages.data
      });
    } catch (err) {
      console.error('Error loading static data:', err);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    
    try {
      const response = await apiClient.post('/profiles/employer', formData);
      onProfileCreated(response.data);
    } catch (err) {
      alert(err.response?.data?.detail || 'Erreur lors de la création du profil');
    } finally {
      setLoading(false);
    }
  };

  const toggleArrayValue = (array, value, field) => {
    const newArray = array.includes(value)
      ? array.filter(item => item !== value)
      : [...array, value];
    
    setFormData({ ...formData, [field]: newArray });
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <Header />
      
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Card>
          <CardHeader>
            <CardTitle className="text-3xl text-center">{t('companyProfile')}</CardTitle>
            <CardDescription className="text-center text-lg">
              {t('createCompanyProfile')}
            </CardDescription>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mt-4">
              <div className="flex items-start">
                <Building className="h-5 w-5 text-blue-600 mt-0.5 mr-2 flex-shrink-0" />
                <div>
                  <p className="text-sm text-blue-800 font-medium">
                    💡 {language === 'fr' ? 'Conseil important' : 'Important tip'}
                  </p>
                  <p className="text-sm text-blue-700 mt-1">
                    {language === 'fr' 
                      ? 'Plus vous remplissez de détails, plus vous attirerez des candidats qualifiés et motivés. Ces informations seront visibles par tous les chercheurs d\'emploi quand ils consultent vos offres.'
                      : 'The more details you provide, the more you\'ll attract qualified and motivated candidates. This information will be visible to all job seekers when they view your job postings.'
                    }
                  </p>
                </div>
              </div>
            </div>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-8">
              {/* Section 1: Informations de base */}
              <div className="border-b pb-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  📋 {language === 'fr' ? 'Informations de base' : 'Basic Information'}
                </h3>
                
                <div className="grid md:grid-cols-2 gap-6">
                  <div>
                    <Label htmlFor="company_name">
                      {t('companyName')} *
                    </Label>
                    <Input
                      id="company_name"
                      value={formData.company_name}
                      onChange={(e) => setFormData({...formData, company_name: e.target.value})}
                      placeholder="Ex: Restaurant Chez Mario"
                      required
                    />
                  </div>

                  <div>
                    <Label htmlFor="contact_person">
                      {t('contactPerson')} *
                    </Label>
                    <Input
                      id="contact_person"
                      value={formData.contact_person}
                      onChange={(e) => setFormData({...formData, contact_person: e.target.value})}
                      placeholder="Ex: Mario Rossi, Gérant"
                      required
                    />
                  </div>
                </div>

                <div className="grid md:grid-cols-2 gap-6 mt-4">
                  <div>
                    <Label htmlFor="address">{t('address')} *</Label>
                    <Input
                      id="address"
                      value={formData.address}
                      onChange={(e) => setFormData({...formData, address: e.target.value})}
                      placeholder="123 Rue Saint-Catherine, Montréal, QC"
                      required
                    />
                  </div>

                  <div>
                    <Label htmlFor="phone">{t('phone')}</Label>
                    <Input
                      id="phone"
                      type="tel"
                      value={formData.phone}
                      onChange={(e) => setFormData({...formData, phone: e.target.value})}
                      placeholder="(514) 123-4567"
                    />
                  </div>
                </div>

                <div className="grid md:grid-cols-2 gap-6 mt-4">
                  <div>
                    <Label htmlFor="company_size">
                      {language === 'fr' ? 'Taille de l\'entreprise' : 'Company Size'}
                    </Label>
                    <Select 
                      value={formData.company_size} 
                      onValueChange={(value) => setFormData({...formData, company_size: value})}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder={language === 'fr' ? 'Sélectionnez...' : 'Select...'} />
                      </SelectTrigger>
                      <SelectContent>
                        {staticData.companySizes.map((size) => (
                          <SelectItem key={size.value} value={size.value}>
                            {language === 'fr' ? size.label_fr : size.label_en}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>

                  <div>
                    <Label htmlFor="industry_sector">
                      {language === 'fr' ? 'Secteur d\'activité' : 'Industry Sector'}
                    </Label>
                    <Select 
                      value={formData.industry_sector} 
                      onValueChange={(value) => setFormData({...formData, industry_sector: value})}
                    >
                      <SelectTrigger>
                        <SelectValue placeholder={language === 'fr' ? 'Sélectionnez...' : 'Select...'} />
                      </SelectTrigger>
                      <SelectContent>
                        {staticData.industrySectors.map((sector) => (
                          <SelectItem key={sector.value} value={sector.value}>
                            {language === 'fr' ? sector.label_fr : sector.label_en}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  </div>
                </div>
              </div>

              {/* Section 2: Description détaillée */}
              <div className="border-b pb-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  ✨ {language === 'fr' ? 'Décrivez votre entreprise' : 'Describe Your Company'}
                </h3>

                <div>
                  <Label htmlFor="description" className="text-base font-medium">
                    {t('companyDescription')} *
                  </Label>
                  <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-3 mt-1 mb-2">
                    <p className="text-sm text-yellow-800">
                      <strong>🎯 {language === 'fr' ? 'Instructions importantes' : 'Important Instructions'} :</strong>
                    </p>
                    <ul className="text-sm text-yellow-700 mt-1 space-y-1">
                      <li>• {language === 'fr' 
                        ? 'Décrivez ce qui rend votre entreprise unique et attrayante'
                        : 'Describe what makes your company unique and attractive'
                      }</li>
                      <li>• {language === 'fr' 
                        ? 'Mentionnez votre mission, vos valeurs, votre histoire'
                        : 'Mention your mission, values, and story'
                      }</li>
                      <li>• {language === 'fr' 
                        ? 'Expliquez pourquoi c\'est un bon endroit pour commencer une carrière'
                        : 'Explain why it\'s a great place to start a career'
                      }</li>
                      <li>• {language === 'fr' 
                        ? 'Cette description sera vue par TOUS les candidats potentiels'
                        : 'This description will be seen by ALL potential candidates'
                      }</li>
                    </ul>
                  </div>
                  <Textarea
                    id="description"
                    value={formData.description}
                    onChange={(e) => setFormData({...formData, description: e.target.value})}
                    placeholder={language === 'fr' 
                      ? 'Ex: Nous sommes une pizzeria familiale établie depuis 15 ans dans le cœur de Montréal. Notre mission est d\'offrir des pizzas authentiques dans une atmosphère chaleureuse. Nous croyons en la formation de nos employés et plusieurs de nos gérants ont commencé comme serveurs. Nous offrons un environnement de travail respectueux où chacun peut apprendre et grandir...'
                      : 'Ex: We are a family pizzeria established 15 years ago in the heart of Montreal. Our mission is to offer authentic pizzas in a warm atmosphere. We believe in training our employees and several of our managers started as servers. We offer a respectful work environment where everyone can learn and grow...'
                    }
                    rows={5}
                    required
                  />
                  <div className="text-xs text-gray-500 mt-1">
                    {language === 'fr' 
                      ? 'Minimum recommandé: 100 mots pour bien décrire votre entreprise'
                      : 'Recommended minimum: 100 words to properly describe your company'
                    }
                  </div>
                </div>

                <div className="mt-6">
                  <Label htmlFor="company_culture">
                    🏢 {language === 'fr' ? 'Culture d\'entreprise et valeurs' : 'Company Culture & Values'}
                  </Label>
                  <Textarea
                    id="company_culture"
                    value={formData.company_culture}
                    onChange={(e) => setFormData({...formData, company_culture: e.target.value})}
                    placeholder={language === 'fr' 
                      ? 'Ex: Nous valorisons le travail d\'équipe, l\'honnêteté, et l\'apprentissage continu. Notre équipe est comme une famille où nous nous entraidons. Nous croyons que chaque employé mérite respect et reconnaissance...'
                      : 'Ex: We value teamwork, honesty, and continuous learning. Our team is like a family where we help each other. We believe every employee deserves respect and recognition...'
                    }
                    rows={3}
                  />
                </div>

                <div className="mt-6">
                  <Label htmlFor="work_environment">
                    🌟 {language === 'fr' ? 'Environnement de travail' : 'Work Environment'}
                  </Label>
                  <Textarea
                    id="work_environment"
                    value={formData.work_environment}
                    onChange={(e) => setFormData({...formData, work_environment: e.target.value})}
                    placeholder={language === 'fr' 
                      ? 'Ex: Ambiance décontractée et dynamique. Local moderne avec cuisine ouverte. Équipe jeune et énergique. Musique d\'ambiance. Pas de stress inutile - nous préférons la communication ouverte...'
                      : 'Ex: Relaxed and dynamic atmosphere. Modern location with open kitchen. Young and energetic team. Ambient music. No unnecessary stress - we prefer open communication...'
                    }
                    rows={3}
                  />
                </div>
              </div>

              {/* Section 3: Avantages et conditions */}
              <div className="border-b pb-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  🎁 {language === 'fr' ? 'Avantages et conditions de travail' : 'Benefits & Working Conditions'}
                </h3>

                <div>
                  <Label htmlFor="benefits_offered">
                    {language === 'fr' ? 'Avantages offerts' : 'Benefits Offered'}
                  </Label>
                  <Textarea
                    id="benefits_offered"
                    value={formData.benefits_offered}
                    onChange={(e) => setFormData({...formData, benefits_offered: e.target.value})}
                    placeholder={language === 'fr' 
                      ? 'Ex: • Repas gratuits pendant les quarts de travail • Pourboires partagés équitablement • Horaires flexibles pour étudiants • Formation payée • Rabais employé 20% • Possibilités d\'avancement • Ambiance de travail conviviale...'
                      : 'Ex: • Free meals during shifts • Tips shared fairly • Flexible schedules for students • Paid training • 20% employee discount • Advancement opportunities • Friendly work atmosphere...'
                    }
                    rows={4}
                  />
                </div>

                <div className="grid md:grid-cols-2 gap-6 mt-6">
                  <div>
                    <Label htmlFor="dress_code">
                      👔 {language === 'fr' ? 'Code vestimentaire / Uniforme' : 'Dress Code / Uniform'}
                    </Label>
                    <Textarea
                      id="dress_code"
                      value={formData.dress_code}
                      onChange={(e) => setFormData({...formData, dress_code: e.target.value})}
                      placeholder={language === 'fr' 
                        ? 'Ex: Uniforme fourni (polo noir et pantalon). Chaussures fermées requises. Style décontracté acceptable.'
                        : 'Ex: Uniform provided (black polo and pants). Closed shoes required. Casual style acceptable.'
                      }
                      rows={2}
                    />
                  </div>

                  <div>
                    <Label htmlFor="training_provided">
                      📚 {language === 'fr' ? 'Formation et développement' : 'Training & Development'}
                    </Label>
                    <Textarea
                      id="training_provided"
                      value={formData.training_provided}
                      onChange={(e) => setFormData({...formData, training_provided: e.target.value})}
                      placeholder={language === 'fr' 
                        ? 'Ex: Formation complète de 2 semaines. Mentorat avec employé expérimenté. Formation continue en service clientèle.'
                        : 'Ex: Complete 2-week training. Mentorship with experienced employee. Ongoing customer service training.'
                      }
                      rows={2}
                    />
                  </div>
                </div>
              </div>

              {/* Section 4: Exigences linguistiques */}
              <div>
                <h3 className="text-xl font-semibold text-gray-900 mb-4">
                  🗣️ {language === 'fr' ? 'Exigences linguistiques' : 'Language Requirements'}
                </h3>

                <div>
                  <Label>{language === 'fr' ? 'Langues requises ou préférées' : 'Required or Preferred Languages'}</Label>
                  <div className="grid grid-cols-2 md:grid-cols-3 gap-2 mt-2">
                    {staticData.languages.map((lang) => (
                      <div key={lang.value} className="flex items-center space-x-2">
                        <Checkbox
                          id={`lang-${lang.value}`}
                          checked={formData.languages_required.includes(lang.value)}
                          onCheckedChange={() => toggleArrayValue(formData.languages_required, lang.value, 'languages_required')}
                        />
                        <Label htmlFor={`lang-${lang.value}`} className="text-sm">
                          {language === 'fr' ? lang.label_fr : lang.label_en}
                        </Label>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                <div className="flex items-start">
                  <Star className="h-5 w-5 text-green-600 mt-0.5 mr-2 flex-shrink-0" />
                  <div>
                    <p className="text-sm text-green-800 font-medium">
                      🎯 {language === 'fr' ? 'Rappel important' : 'Important Reminder'}
                    </p>
                    <p className="text-sm text-green-700 mt-1">
                      {language === 'fr' 
                        ? 'Toutes ces informations seront visibles par les chercheurs d\'emploi et les aideront à décider s\'ils veulent postuler chez vous. Plus vous êtes transparent et détaillé, plus vous attirerez des candidats qui correspondent vraiment à votre entreprise !'
                        : 'All this information will be visible to job seekers and will help them decide if they want to apply to your company. The more transparent and detailed you are, the more you\'ll attract candidates who truly fit your company!'
                      }
                    </p>
                  </div>
                </div>
              </div>

              <Button type="submit" className="w-full text-lg py-3" disabled={loading}>
                {loading ? (
                  <>
                    <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
                    {language === 'fr' ? 'Création en cours...' : 'Creating...'}
                  </>
                ) : (
                  <>
                    <Building className="h-5 w-5 mr-2" />
                    {t('createCompanyProfile2')}
                  </>
                )}
              </Button>
            </form>
          </CardContent>
        </Card>
      </div>
    </div>
  );
};

// Main App Component
const App = () => {
  const { isAuthenticated, user, login } = useAuth();
  const [selectedRole, setSelectedRole] = useState(null);
  const [showAuth, setShowAuth] = useState(false);

  const handleRoleSelect = (role) => {
    setSelectedRole(role);
    setShowAuth(true);
  };

  const handleAuthSuccess = (token, userData) => {
    login(token, userData);
  };

  const handleBack = () => {
    setShowAuth(false);
    setSelectedRole(null);
  };

  if (!isAuthenticated()) {
    if (showAuth && selectedRole) {
      return (
        <AuthForm 
          role={selectedRole}
          onBack={handleBack}
          onAuthSuccess={handleAuthSuccess}
        />
      );
    }
    
    return <RoleSelectionLanding onRoleSelect={handleRoleSelect} />;
  }

  if (!user.role) {
    return <RoleSelection />;
  }

  return (
    <Routes>
      <Route 
        path="/" 
        element={
          user.role === 'job_seeker' ? (
            <JobSeekerDashboard />
          ) : (
            <EmployerDashboard />
          )
        } 
      />
      <Route 
        path="/my-account" 
        element={
          user.role === 'job_seeker' ? (
            <MyAccount />
          ) : (
            <Navigate to="/" />
          )
        } 
      />
      <Route path="*" element={<Navigate to="/" />} />
    </Routes>
  );
};

const AppWithRouter = () => (
  <Router>
    <LanguageProvider>
      <AuthProvider>
        <App />
      </AuthProvider>
    </LanguageProvider>
  </Router>
);

export default AppWithRouter;