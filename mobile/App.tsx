import React, { useState } from "react";
import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";
import { StatusBar } from "expo-status-bar";
import { RosewoodTheme as T } from "./src/theme/tokens";
import {
  AIAssistantScreen,
  AuthScreen,
  BrandCollaborationsScreen,
  CalendarScreen,
  CampaignDetailsScreen,
  DashboardHomeScreen,
  ExpenseTrackerScreen,
  InvoicesScreen,
  NotificationsScreen,
  OnboardingScreen,
  RecommendationsScreen,
  RevenueProfitScreen,
  SettingsScreen,
  SocialAnalyticsScreen,
  SplashScreen,
  TaxCenterScreen,
} from "./src/screens/AllScreens";

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

function MainTabs({ onLogout }: { onLogout: () => void }) {
  return (
    <Tab.Navigator
      screenOptions={{
        headerStyle: { backgroundColor: T.background },
        headerTintColor: T.text,
        tabBarStyle: { backgroundColor: T.card, borderTopColor: "rgba(138,113,97,0.25)" },
        tabBarActiveTintColor: T.primary,
        tabBarInactiveTintColor: T.textSecondary,
      }}
    >
      <Tab.Screen name="Dashboard" component={DashboardHomeScreen} />
      <Tab.Screen name="Brands" component={BrandCollaborationsScreen} />
      <Tab.Screen name="Expenses" component={ExpenseTrackerScreen} />
      <Tab.Screen name="AI" component={AIAssistantScreen} />
      <Tab.Screen name="Settings">{() => <SettingsScreen onLogout={onLogout} />}</Tab.Screen>
    </Tab.Navigator>
  );
}

export default function App() {
  const [stage, setStage] = useState<"splash" | "onboarding" | "auth" | "app">("splash");

  if (stage === "splash") return <SplashScreen onReady={() => setStage("onboarding")} />;
  if (stage === "onboarding") return <OnboardingScreen onDone={() => setStage("auth")} />;
  if (stage === "auth") return <AuthScreen onAuthenticated={() => setStage("app")} />;

  return (
    <NavigationContainer>
      <StatusBar style="dark" />
      <Stack.Navigator screenOptions={{ headerStyle: { backgroundColor: T.background }, headerTintColor: T.text }}>
        <Stack.Screen name="Home" options={{ headerShown: false }}>
          {() => <MainTabs onLogout={() => setStage("auth")} />}
        </Stack.Screen>
        <Stack.Screen name="SocialAnalytics" component={SocialAnalyticsScreen} options={{ title: "Social Analytics" }} />
        <Stack.Screen name="Recommendations" component={RecommendationsScreen} options={{ title: "AI Recommendations" }} />
        <Stack.Screen name="Calendar" component={CalendarScreen} options={{ title: "Content Calendar" }} />
        <Stack.Screen name="CampaignDetails" component={CampaignDetailsScreen} options={{ title: "Campaign Details" }} />
        <Stack.Screen name="RevenueProfit" component={RevenueProfitScreen} options={{ title: "Revenue & Profit" }} />
        <Stack.Screen name="Invoices" component={InvoicesScreen} options={{ title: "Invoices" }} />
        <Stack.Screen name="TaxCenter" component={TaxCenterScreen} options={{ title: "Tax Center" }} />
        <Stack.Screen name="Notifications" component={NotificationsScreen} options={{ title: "Notifications" }} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
