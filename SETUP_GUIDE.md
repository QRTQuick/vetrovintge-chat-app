# VetroVintge Chat - Production-Ready Flutter & Firebase Chat Application

A WhatsApp-like, scalable, real-time chat application built with Flutter and Firebase, supporting Android, Windows, and macOS platforms.

## Table of Contents

1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Prerequisites](#prerequisites)
5. [Setup Instructions](#setup-instructions)
6. [Firebase Configuration](#firebase-configuration)
7. [Building & Deployment](#building--deployment)
8. [Project Structure](#project-structure)
9. [Features](#features)
10. [API Documentation](#api-documentation)

---

## Project Overview

VetroVintge Chat is a production-ready messaging application that implements WhatsApp's core architecture and messaging logic without voice/video calls. It features:

- **Real-time messaging** with Firestore
- **Phone number authentication** with OTP
- **Message status tracking** (sent, delivered, read)
- **Presence system** (online/offline, typing indicators)
- **Push notifications** via Firebase Cloud Messaging
- **Cross-platform support** (Android, Windows, macOS)
- **Clean Architecture** with Riverpod state management
- **Local caching** for offline support
- **Security-first** design with Firestore rules

---

## Architecture

### Clean Architecture Layers

```
lib/
├── core/              # Business logic, services, constants
├── data/              # Models, repositories, datasources
├── features/          # Feature-specific logic
└── presentation/      # UI, screens, widgets, providers
```

### Data Flow

```
UI (Screens) 
  ↓
Riverpod Providers (State Management)
  ↓
Services (AuthService, ChatService, UserService)
  ↓
Firebase (Firestore, Storage, Auth, Cloud Functions)
```

---

## Tech Stack

### Frontend
- **Flutter 3.16.0+** - Latest stable
- **Dart 3.0+** - Type-safe language
- **Riverpod 2.4** - State management
- **Hive 2.2** - Local caching
- **Firebase Packages** - Cloud integration

### Backend
- **Firebase Authentication** - Phone OTP login
- **Cloud Firestore** - Real-time database
- **Firebase Cloud Messaging** - Push notifications
- **Firebase Storage** - File/image storage
- **Cloud Functions** - Notification logic

### DevOps
- **GitHub Actions** - CI/CD pipeline
- **Firebase Hosting** - Cloud deployment

---

## Prerequisites

Before starting, ensure you have:

1. **Flutter SDK** (3.16.0 or later)
   ```bash
   flutter --version
   ```

2. **Dart SDK** (3.0 or later)
   ```bash
   dart --version
   ```

3. **Firebase CLI**
   ```bash
   npm install -g firebase-tools
   ```

4. **Git**
   ```bash
   git --version
   ```

5. **Platform SDKs**
   - **Android**: JDK 11+, Android SDK 31+
   - **Windows**: Visual Studio with C++ tools
   - **macOS**: Xcode 14+

---

## Setup Instructions

### Step 1: Clone the Repository

```bash
git clone https://github.com/QRTQuick/vetrovintge-chat-app.git
cd vetrovintge-chat-app
```

### Step 2: Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com)
2. Click "Create Project"
3. Enter project name: `vetrovintge-chat`
4. Enable Google Analytics (optional)
5. Create project

### Step 3: Setup Firebase Services

#### Enable Authentication
```bash
# In Firebase Console:
# 1. Go to Authentication → Sign-in method
# 2. Enable "Phone" provider
# 3. Configure phone authentication
```

#### Create Firestore Database
```bash
# In Firebase Console:
# 1. Go to Firestore Database
# 2. Click "Create Database"
# 3. Start in Production mode
# 4. Select region (us-central1 recommended)
```

#### Enable Storage
```bash
# In Firebase Console:
# 1. Go to Storage
# 2. Create new bucket
# 3. Use default location
```

#### Enable Cloud Messaging
```bash
# In Firebase Console:
# 1. Go to Cloud Messaging
# 2. Note down Server Key and Sender ID
```

### Step 4: Configure Flutter Project

#### Download Firebase Configuration

**For Android:**
```bash
# Install FlutterFire CLI
dart pub global activate flutterfire_cli

# Configure Firebase for Android
flutterfire configure --platforms=android

# This will create google-services.json
```

**For macOS/Windows:**
```bash
# Configure for each platform
flutterfire configure --platforms=macos,windows
```

#### Update firebase_options.dart

Replace placeholder values in `lib/firebase_options.dart`:

```dart
// Example for Android
static const FirebaseOptions android = FirebaseOptions(
  apiKey: 'YOUR_ANDROID_API_KEY',
  appId: 'YOUR_ANDROID_APP_ID',
  messagingSenderId: 'YOUR_MESSAGING_SENDER_ID',
  projectId: 'your-project-id',
  storageBucket: 'your-project-id.appspot.com',
);
```

Get these values from:
1. Firebase Console → Project Settings → General
2. Download `google-services.json` (Android)
3. Download `GoogleService-Info.plist` (iOS/macOS)

### Step 5: Install Dependencies

```bash
# Get Flutter dependencies
flutter pub get

# Build code generation (for Hive)
flutter pub run build_runner build
```

### Step 6: Deploy Firestore Rules

```bash
# Ensure you're logged in to Firebase
firebase login

# Deploy security rules
firebase deploy --only firestore:rules
```

### Step 7: Deploy Cloud Functions

```bash
cd functions
npm install
firebase deploy --only functions
cd ..
```

---

## Firebase Configuration

### Firestore Data Model

#### users/{uid}
```json
{
  "uid": "user123",
  "phone": "+1234567890",
  "name": "John Doe",
  "photoUrl": "https://...",
  "status": "Hey there!",
  "isOnline": true,
  "lastSeen": "2024-03-02T10:30:00Z",
  "fcmToken": "token123xyz",
  "createdAt": "2024-02-15T08:00:00Z"
}
```

#### chats/{chatId}
```json
{
  "participants": ["user1", "user2"],
  "lastMessage": "See you later!",
  "lastMessageTime": "2024-03-02T10:30:00Z",
  "lastSenderId": "user1",
  "createdAt": "2024-02-15T08:00:00Z"
}
```

#### chats/{chatId}/messages/{messageId}
```json
{
  "messageId": "msg-uuid",
  "chatId": "user1_user2",
  "senderId": "user1",
  "receiverId": "user2",
  "timestamp": "2024-03-02T10:30:00Z",
  "type": "text",
  "content": "Hello!",
  "status": "read",
  "isDeleted": false
}
```

#### chats/{chatId}/typing/{userId}
```json
{
  "typingAt": "2024-03-02T10:30:00Z"
}
```

### Composite Indexes

Create these composite indexes in Firestore Console:

1. **For efficient chat queries:**
   - Collection: `chats`
   - Fields: `participants` (Asc), `lastMessageTime` (Desc)

2. **For message pagination:**
   - Collection: `messages`
   - Fields: `chatId` (Asc), `timestamp` (Desc)

3. **For user search:**
   - Collection: `users`
   - Fields: `phone` (Asc)

---

## Building & Deployment

### Local Testing

#### Run on Android Emulator
```bash
flutter run -t lib/main.dart
```

#### Run on Windows
```bash
flutter run -d windows
```

#### Run on macOS
```bash
flutter run -d macos
```

### Building Release Versions

#### Android APK
```bash
flutter build apk --release --split-per-abi
# Builds:
# - build/app/outputs/flutter-apk/app-armeabi-v7a-release.apk
# - build/app/outputs/flutter-apk/app-arm64-v8a-release.apk
# - build/app/outputs/flutter-apk/app-x86_64-release.apk
```

#### Android App Bundle
```bash
flutter build appbundle --release
# Output: build/app/outputs/bundle/release/app-release.aab
```

#### Windows EXE
```bash
flutter build windows --release
# Output: build/windows/runner/Release/
```

#### macOS APP
```bash
flutter build macos --release
# Output: build/macos/Build/Products/Release/vetrovintge_chat_app.app
```

### GitHub Actions CI/CD

The project includes three automated workflows:

1. **build-android.yml** - Builds Android APK on every push
2. **build-windows.yml** - Builds Windows executable
3. **build-macos.yml** - Builds macOS app
4. **firebase-deploy.yml** - Deploys Cloud Functions and rules

To enable CI/CD:

```bash
# Configure GitHub Secrets
# 1. Go to Settings → Secrets and variables → Actions
# 2. Add the following secrets:
#    - FIREBASE_TOKEN (from: firebase login:ci)
#    - FIREBASE_PROJECT_ID
```

Get Firebase token:
```bash
firebase login:ci
# Copy the token and add to GitHub Secrets as FIREBASE_TOKEN
```

### Deployment to Production

#### Android Play Store
```bash
# Sign the APK/AAB
flutter build appbundle --release

# Upload to Google Play Console
# 1. Create app in Google Play Console
# 2. Upload signed bundle
# 3. Fill metadata and submit for review
```

#### Windows Distribution
```bash
# Create installer using MSIX
flutter build windows --release

# Use Windows App Installer for distribution
# Or create MSI installer for enterprise
```

#### macOS App Store
```bash
# Build for release
flutter build macos --release

# Create DMG for distribution
mkdir -p dist
cp -r build/macos/Build/Products/Release/vetrovintge_chat_app.app dist/

hdiutil create -volname "VetroVintge Chat" \
  -srcfolder dist \
  -ov -format UDZO \
  vetrovintge-chat.dmg
```

---

## Project Structure

```
vetrovintge-chat-app/
├── .github/
│   └── workflows/
│       ├── build-android.yml      # Android build workflow
│       ├── build-windows.yml      # Windows build workflow
│       ├── build-macos.yml        # macOS build workflow
│       └── firebase-deploy.yml    # Firebase deployment
├── functions/                      # Cloud Functions
│   ├── index.js                   # Firebase Cloud Functions
│   └── package.json
├── lib/
│   ├── core/
│   │   ├── constants/
│   │   │   └── app_constants.dart
│   │   ├── utils/
│   │   │   └── extensions.dart
│   │   └── services/
│   │       ├── auth_service.dart
│   │       ├── chat_service.dart
│   │       ├── firestore_service.dart
│   │       ├── presence_service.dart
│   │       └── user_service.dart
│   ├── data/
│   │   ├── datasources/           # Firebase datasources
│   │   ├── models/
│   │   │   ├── message_model.dart
│   │   │   └── user_model.dart
│   │   └── repositories/          # Repository implementations
│   ├── features/
│   │   ├── auth/                  # Authentication feature
│   │   ├── chat/                  # Chat feature
│   │   ├── contacts/              # Contacts feature
│   │   └── home/                  # Home/chat list feature
│   ├── presentation/
│   │   ├── providers/             # Riverpod providers
│   │   │   ├── auth_provider.dart
│   │   │   ├── chat_provider.dart
│   │   │   └── user_provider.dart
│   │   ├── screens/
│   │   │   ├── auth_screen.dart
│   │   │   ├── home_screen.dart
│   │   │   └── splash_screen.dart
│   │   └── widgets/
│   │       ├── chat_bubble.dart
│   │       ├── message_input.dart
│   │       └── chat_list_item.dart
│   ├── firebase_options.dart      # Firebase configuration
│   └── main.dart                  # App entry point
├── test/                          # Unit and widget tests
├── firestore.rules                # Firestore security rules
├── pubspec.yaml                   # Flutter dependencies
├── pubspec.lock
├── README.md
└── LICENSE
```

---

## Features

### ✅ Implemented

- [x] Phone authentication with OTP
- [x] User profile management
- [x] One-to-one messaging
- [x] Message status tracking (sent, delivered, read)
- [x] Real-time message delivery
- [x] Presence system (online/offline, typing indicators)
- [x] Chat list with last message preview
- [x] Unread message count
- [x] Push notifications (Firebase Cloud Messaging)
- [x] Local message caching (Hive)
- [x] Message pagination
- [x] Desktop support (Windows, macOS)
- [x] Dark/Light theme
- [x] Clean architecture
- [x] Riverpod state management

### 🚀 Advanced Features (Optional)

- [ ] Message encryption (AES)
- [ ] Group chats
- [ ] Message deletion (for me / for everyone)
- [ ] Message reactions
- [ ] Media sharing (images, files)
- [ ] Voice notes
- [ ] Video calls
- [ ] Screen sharing

---

## API Documentation

### AuthService

```dart
// Verify phone number and send OTP
Future<void> verifyPhoneNumber(
  String phoneNumber, {
  required Function(String verificationId) onCodeSent,
  required Function(FirebaseAuthException error) onError,
})

// Sign in with OTP
Future<UserCredential> signInWithOTP(String verificationId, String otp)

// Get current user
User? get currentUser

// Sign out
Future<void> signOut()
```

### ChatService

```dart
// Send message
Future<String> sendMessage({
  required String chatId,
  required String senderId,
  required String receiverId,
  required String content,
  required MessageType type,
})

// Get messages stream (paginated)
Stream<List<MessageModel>> getMessages(String chatId, {int limit = 20})

// Update message status
Future<void> updateMessageStatus(String chatId, String messageId, MessageStatus status)

// Create or get chat
Future<String> createOrGetChat({required String userId1, required String userId2})

// Delete message
Future<void> deleteMessage(String chatId, String messageId)
```

### UserService

```dart
// Save user profile
Future<void> saveUserProfile({
  required String uid,
  required String phone,
  required String name,
  required String photoUrl,
})

// Get user by UID
Future<UserModel?> getUserById(String uid)

// Stream user profile
Stream<UserModel?> getUserStream(String uid)

// Search users by phone
Future<List<UserModel>> searchUsersByPhone(String phone)

// Update user status
Future<void> updateUserStatus({required String uid, required String status})

// Update profile picture
Future<void> updateUserProfilePicture({required String uid, required String photoUrl})
```

### PresenceService

```dart
// Update user presence
Future<void> updatePresence({required String userId, required bool isOnline})

// Set typing indicator
Future<void> setTypingIndicator({required String chatId, required String userId, required bool isTyping})

// Get typing users stream
Stream<List<String>> getTypingUsers(String chatId)

// Get user presence stream
Stream<Map<String, dynamic>> getUserPresence(String userId)
```

---

## Firestore Security Rules

See [firestore.rules](firestore.rules) for complete security implementation:

- ✅ Users can only read other users' public profiles
- ✅ Users can only modify their own profile
- ✅ Only chat participants can read/write messages
- ✅ Message senderId must match authenticated user
- ✅ No direct collection scans allowed
- ✅ Indexed queries for performance

---

## Cloud Functions

### notifyNewMessage

Triggers on new message creation and sends push notification to recipient:

- Checks recipient's FCM token
- Sends notification with message preview
- Includes chat ID and sender info for click handling

### updateMessageStatus

Callable function to batch update message status (sent → delivered → read):

- Validates user authentication
- Uses batch writes for atomicity
- Updates lastMessageTime on chat document

### updateUserPresence

Callable function to update user online status:

- Updates isOnline, lastSeen fields
- Called on app foreground/background
- Server timestamp ensures accuracy

---

## Troubleshooting

### Common Issues

**Issue: "Project not found" error when running app**
```bash
# Solution: Ensure firebase_options.dart has correct values
# Update with your project ID from Firebase Console
```

**Issue: Firebase authentication not working**
```bash
# Solution: Verify Phone authentication is enabled in Firebase Console
# Check: Authentication → Sign-in providers → Phone
```

**Issue: Messages not persisting locally**
```bash
# Solution: Run Hive code generation
flutter pub run build_runner build --delete-conflicting-outputs
```

**Issue: Notifications not working**
```bash
# Solution: 
# 1. Check FCM token is saved in Firestore users/{uid}/fcmToken
# 2. Verify Cloud Functions deployed successfully
# 3. Check Cloud Messaging is enabled in Firebase Console
```

### Debug Logs

Enable debug logging:

```dart
// In main.dart
FirebaseFirestore.instance.settings = const Settings(
  persistenceEnabled: true,
);
```

---

## Performance Optimization

### Message Pagination

```dart
// Load 20 messages at a time
Stream<List<MessageModel>> getMessages(String chatId, {int limit = 20})

// Infinite scroll implementation:
// When user scrolls up, fetch older messages
// Keep cursor at DocumentSnapshot for efficient pagination
```

### Index Optimization

- ✅ Composite indexes for sorted queries
- ✅ Indexed fields prevent full collection scans
- ✅ Limits on query results (limit(20))
- ✅ Firestore automatically optimizes for ordered fields

### Caching Strategy

- Local Hive cache for instant UI
- Sync with Firestore when online
- Automatic sync on app resume
- Offline mode with cached data

---

## Security Checklist

- ✅ Phone OTP authentication
- ✅ Firebase Security Rules enforced
- ✅ User data validation on server
- ✅ Message encryption ready (optional)
- ✅ XSS/CSRF protection (Flutter web safe)
- ✅ Token refresh automated
- ✅ Sensitive data in environment variables

---

## Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## License

This project is licensed under the MIT License - see [LICENSE](LICENSE) file.

---

## Support

For issues and questions:
- Open GitHub Issue
- Check existing documentation
- Review Firebase documentation
- Check Flutter documentation

---

## Roadmap

- [ ] Group messaging
- [ ] Voice calls
- [ ] Video calls
- [ ] Media gallery
- [ ] Message search
- [ ] User blocking
- [ ] Chat backup/export
- [ ] Message reactions
- [ ] Story/status

---

## Contributors

- **VetroVintge Team** - Initial development

---

**Last Updated**: March 2, 2026
**Flutter Version**: 3.16.0+
**Dart Version**: 3.0+
