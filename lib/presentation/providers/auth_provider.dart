import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:firebase_auth/firebase_auth.dart';
import '../../../core/services/auth_service.dart';
import '../../../core/services/user_service.dart';
import '../../../data/models/user_model.dart';

final authServiceProvider = Provider((ref) => AuthService());
final userServiceProvider = Provider((ref) => UserService());

final authStateProvider = StreamProvider<User?>((ref) {
  final authService = ref.watch(authServiceProvider);
  return authService.authStateStream;
});

final currentUserProvider = FutureProvider<User?>((ref) async {
  final user = ref.watch(authStateProvider).valueOrNull;
  return user;
});

final currentUserProfileProvider =
    FutureProvider<UserModel?>((ref) async {
  final user = ref.watch(authStateProvider).valueOrNull;
  if (user == null) return null;

  final userService = ref.watch(userServiceProvider);
  return userService.getUserById(user.uid);
});

// State notifier for phone verification
class PhoneVerificationState {
  final String? verificationId;
  final bool isCodeSent;
  final String? error;

  PhoneVerificationState({
    this.verificationId,
    this.isCodeSent = false,
    this.error,
  });

  PhoneVerificationState copyWith({
    String? verificationId,
    bool? isCodeSent,
    String? error,
  }) =>
      PhoneVerificationState(
        verificationId: verificationId ?? this.verificationId,
        isCodeSent: isCodeSent ?? this.isCodeSent,
        error: error ?? this.error,
      );
}

class PhoneVerificationNotifier
    extends StateNotifier<PhoneVerificationState> {
  final AuthService _authService;

  PhoneVerificationNotifier(this._authService)
      : super(PhoneVerificationState());

  Future<void> verifyPhoneNumber(String phoneNumber) async {
    state = state.copyWith(error: null);
    try {
      await _authService.verifyPhoneNumber(
        phoneNumber,
        onCodeSent: (verificationId) {
          state = state.copyWith(
            verificationId: verificationId,
            isCodeSent: true,
          );
        },
        onError: (error) {
          state = state.copyWith(error: error.message);
        },
      );
    } catch (e) {
      state = state.copyWith(error: e.toString());
    }
  }

  Future<bool> verifyOTP(String otp) async {
    if (state.verificationId == null) {
      state = state.copyWith(error: 'Verification ID not found');
      return false;
    }

    try {
      await _authService.signInWithOTP(state.verificationId!, otp);
      return true;
    } on FirebaseAuthException catch (e) {
      state = state.copyWith(error: e.message);
      return false;
    }
  }

  void reset() {
    state = PhoneVerificationState();
  }
}

final phoneVerificationProvider =
    StateNotifierProvider<PhoneVerificationNotifier, PhoneVerificationState>(
  (ref) {
    final authService = ref.watch(authServiceProvider);
    return PhoneVerificationNotifier(authService);
  },
);
