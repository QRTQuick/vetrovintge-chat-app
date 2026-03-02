# VetroVintge Chat App - Project Manifest & Index

## 📋 Complete File Index

### Core Configuration
- **pubspec.yaml** - Flutter dependencies and project metadata
- **firebase.json** - Firebase and emulator configuration
- **.firebaserc** - Firebase project settings
- **.gitignore** - Git ignore rules
- **LICENSE** - MIT License

### Documentation
- **README.md** - Project overview and quick start
- **SETUP_GUIDE.md** - Detailed setup instructions for production
- **IMPLEMENTATION_GUIDE.md** - Code patterns, best practices
- **QUICK_REFERENCE.md** - Command reference and quick lookup
- **PROJECT_MANIFEST.md** - This file

### App Entry Point
- **lib/main.dart** - Application entry point, routing setup
- **lib/firebase_options.dart** - Firebase configuration for all platforms

### Core Services (lib/core/services/)
- **auth_service.dart** - Phone OTP authentication
- **chat_service.dart** - Message CRUD operations
- **user_service.dart** - User profile management
- **presence_service.dart** - Online status and typing indicators
- **notification_service.dart** - FCM setup and local notifications
- **firestore_service.dart** - Firestore database access
- **encryption_service.dart** - Optional AES message encryption

### Core Constants & Utils (lib/core/)
- **constants/app_constants.dart** - App-wide constants
- **utils/extensions.dart** - DateTime, String extension methods

### Data Models (lib/data/models/)
- **message_model.dart** - Message data structure
- **user_model.dart** - User profile data structure

### Data Layer (lib/data/)
- **repositories/** - Repository pattern implementations
- **datasources/** - Firebase datasources (expandable)

### Presentation Features (lib/features/)

#### Authentication Feature
- **features/auth/** - Phone auth screens and logic

#### Chat Feature
- **features/chat/** - One-to-one chat functionality

#### Contacts Feature
- **features/contacts/** - Contact management

#### Home Feature
- **features/home/** - Chat list, chat selection

### Presentation UI (lib/presentation/)

#### Screens
- **screens/auth_screen.dart** - Phone + OTP authentication UI
- **screens/home_screen.dart** - Chat list display
- **screens/chat_screen.dart** - One-to-one chat interface
- **screens/splash_screen.dart** - App initialization screen

#### Widgets
- **widgets/chat_bubble.dart** - Message display bubble
- **widgets/message_input.dart** - Message input field
- **widgets/chat_list_item.dart** - Chat list item component

#### State Management Providers (Riverpod)
- **providers/auth_provider.dart** - Authentication state
- **providers/chat_provider.dart** - Chat and message state
- **providers/user_provider.dart** - User profile and search state

### Backend (functions/)
- **functions/index.js** - Cloud Functions (notifications, status updates)
- **functions/package.json** - Node dependencies for Cloud Functions

### Security & Rules
- **firestore.rules** - Firestore security rules
- **firestore.indexes.json** - Firestore index definitions (auto-generated)

### CI/CD Workflows (.github/workflows/)
- **build-android.yml** - Android APK build pipeline
- **build-windows.yml** - Windows executable build pipeline
- **build-macos.yml** - macOS app build pipeline
- **firebase-deploy.yml** - Cloud Functions & rules deployment

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────┐
│         Flutter UI Layer                     │
│  (Screens, Widgets, Visual Components)       │
└────────┬────────────────────────────────────┘
         │
┌────────▼────────────────────────────────────┐
│         Riverpod State Management            │
│  (auth_provider, chat_provider, etc)         │
└────────┬────────────────────────────────────┘
         │
┌────────▼────────────────────────────────────┐
│         Core Services (Business Logic)       │
│  Auth, Chat, User, Presence, Notification    │
└────────┬────────────────────────────────────┘
         │
┌────────▼────────────────────────────────────┐
│         Firebase Backend                     │
│  Firestore | Auth | Storage | Messaging      │
│  Cloud Functions | Cloud Messaging           │
└─────────────────────────────────────────────┘
```

---

## 🗄️ Firestore Data Structure

```
Root Collections:
├── users/
│   └── {uid}/
│       ├── uid: string
│       ├── phone: string
│       ├── name: string
│       ├── photoUrl: string
│       ├── status: string
│       ├── isOnline: boolean
│       ├── lastSeen: timestamp
│       ├── fcmToken: string
│       └── createdAt: timestamp
│
└── chats/
    └── {chatId}/
        ├── participants: array
        ├── lastMessage: string
        ├── lastMessageTime: timestamp
        ├── lastSenderId: string
        ├── createdAt: timestamp
        │
        ├── messages/
        │   └── {messageId}/
        │       ├── messageId: string
        │       ├── chatId: string
        │       ├── senderId: string
        │       ├── receiverId: string
        │       ├── timestamp: timestamp
        │       ├── type: enum (text, image, file)
        │       ├── content: string
        │       ├── status: enum (sent, delivered, read)
        │       ├── isDeleted: boolean
        │       └── createdAt: timestamp
        │
        └── typing/
            └── {userId}/
                └── typingAt: timestamp
```

---

## 🔐 Security Model

### Firestore Rules
- Users can only modify their own profile
- Only chat participants can read/write messages
- Message sender must match authenticated user UID
- All queries are indexed to prevent full collection scans

### Cloud Functions
- Server-side validation of message content
- Atomic updates for message status
- FCM token management (recipient's device only)

---

## 📦 Key Dependencies

```
Firebase Packages:
  - firebase_core: 2.24.0     (Initialization)
  - firebase_auth: 4.15.0      (Phone OTP)
  - cloud_firestore: 4.14.0    (Database)
  - firebase_storage: 11.5.0   (File storage)
  - firebase_messaging: 14.7.0 (Push notifications)

State Management:
  - riverpod: 2.4.0            (Providers)
  - flutter_riverpod: 2.4.0    (Flutter integration)

Local Storage:
  - hive: 2.2.3                (Cache)
  - hive_flutter: 1.1.0        (Flutter hive)

UI/Utilities:
  - flutter_screenutil: 5.9.0  (Responsive design)
  - cached_network_image: 3.3.1 (Image caching)
  - uuid: 4.0.0                (ID generation)
  - encrypt: 5.0.1             (AES encryption)
  - intl: 0.19.0               (Internationalization)
  - image_picker: 1.0.4        (Image selection)
```

---

## 🚀 Build & Deployment

### Build Outputs
- **Android**: APK files (split per ABI) in `build/app/outputs/flutter-apk/`
- **Windows**: EXE executable in `build/windows/runner/Release/`
- **macOS**: `.app` bundle in `build/macos/Build/Products/Release/`

### CI/CD Pipeline
- GitHub Actions automatically builds on push to main
- Artifacts uploaded to GitHub Releases
- Cloud Functions deployed via `firebase-deploy.yml`

---

## 🔄 Development Workflow

### Setup Phase
1. Clone repository
2. Create Firebase project
3. Run `flutterfire configure`
4. Run `flutter pub get`
5. Deploy Firestore rules and Cloud Functions

### Development Phase
1. Run `flutter run` for local development
2. Use Firebase emulator for testing (optional)
3. Test on multiple devices/platforms
4. Use hot reload for rapid iteration

### Testing Phase
1. Unit tests: `flutter test`
2. Widget tests: `flutter test test/widgets/`
3. Integration tests: `flutter test integration_test/`
4. Manual testing on real devices

### Deployment Phase
1. Create release branch
2. Update version in pubspec.yaml
3. Push to main (triggers GitHub Actions)
4. Download artifacts from GitHub Releases
5. Upload to app stores

---

## 💡 Key Patterns Used

### Clean Architecture
- Separation of concerns (UI, business logic, data)
- No business logic in widgets
- Reusable services and repositories

### Provider Architecture (Riverpod)
- Reactive state management
- Automatic dependency injection
- Type-safe async operations

### Factory Pattern
- Service creation and singleton management
- Easy mocking for testing

### Repository Pattern
- Abstract data access
- Easy to switch data sources
- Testable interfaces

### Observer Pattern
- App lifecycle monitoring
- Automatic presence updates

---

## 📈 Performance Considerations

1. **Message Pagination** - Load 20 messages per request
2. **Firestore Indexing** - Create composite indexes for sorted queries
3. **Stream Optimization** - Use family providers to scope subscriptions
4. **Local Caching** - Hive for instant UI feedback
5. **Code Splitting** - Feature modules for lazy loading

---

## 🧪 Testing Strategy

- **Unit Tests**: Service layer logic
- **Widget Tests**: Individual UI components
- **Integration Tests**: End-to-end flows
- **Mock Firestore**: `firebase emulator`
- **Device Testing**: Real Android, Windows, macOS devices

---

## 🐛 Debugging Tools

- **Firebase Console**: Monitor Firestore, functions, auth
- **Firebase Emulator**: Local testing without cloud
- **Flutter DevTools**: Performance profiling
- **Riverpod Inspector**: State debugging (extension)

---

## 📱 Platform Support

| Platform | Status | Profile | Notes |
|----------|--------|---------|-------|
| Android 7.0+ | ✅ | Mobile | Primary target |
| Windows 10+ | ✅ | Desktop | Full support |
| macOS 10.14+ | ✅ | Desktop | Full support |
| iOS (add if needed) | ⚠️ | Mobile | Code ready, needs config |
| Web (add if needed) | ⚠️ | Web | Firebase web SDK needed |

---

## 🎓 Learning Resources

- [Flutter Best Practices](https://flutter.dev/docs)
- [Firebase Documentation](https://firebase.google.com/docs/firestore)
- [Riverpod Guide](https://riverpod.dev)
- [Clean Architecture](https://resocoder.com/flutter-clean-architecture)
- [Firestore Optimization](https://firebase.google.com/docs/firestore/best-practices)

---

## 🚨 Common Tasks

### Add a New Feature
1. Create directory in `lib/features/`
2. Add models in `lib/data/models/`
3. Create service in `lib/core/services/`
4. Add Riverpod provider in `lib/presentation/providers/`
5. Create UI in `lib/presentation/`

### Add a Screen
1. Create `.dart` file in `lib/presentation/screens/`
2. Make it a `ConsumerWidget` for Riverpod access
3. Implement using providers and widgets
4. Add route in `main.dart`

### Fix Firestore Rules
1. Edit `firestore.rules`
2. Test with emulator: `firebase emulators:start`
3. Deploy: `firebase deploy --only firestore:rules`

### Update Cloud Functions
1. Edit `functions/index.js`
2. Update `functions/package.json` if dependencies change
3. Deploy: `firebase deploy --only functions`

---

## 🔗 Important URLs

- **Firebase Console**: https://console.firebase.google.com
- **GitHub Repository**: https://github.com/QRTQuick/vetrovintge-chat-app
- **Flutter Pub Dev**: https://pub.dev
- **Dart API Docs**: https://api.dart.dev

---

## ✅ Pre-Launch Checklist

- [ ] All Firebase services configured
- [ ] Firestore rules deployed and tested
- [ ] Cloud Functions deployed
- [ ] Tested on Android device
- [ ] Tested on Windows
- [ ] Tested on macOS
- [ ] GitHub Actions secrets configured
- [ ] Release notes prepared
- [ ] Privacy policy ready (for app store)

---

## 📌 Quick Commands Reference

```bash
# Setup
flutter pub get
flutterfire configure --platforms=android,windows,macos

# Development
flutter run
flutter pub run build_runner build

# Testing
flutter test

# Building
flutter build apk --release
flutter build windows --release
flutter build macos --release

# Firebase
firebase login
firebase deploy
firebase emulators:start
```

---

**Document Version**: 1.0
**Last Updated**: March 2, 2026
**Target Audience**: Developers, DevOps Engineers
**Status**: Production Ready
