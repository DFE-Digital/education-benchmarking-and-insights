using System.Security.Claims;
using Microsoft.AspNetCore.Authentication;

namespace Web.App.TestSignIn;

public class TestSignInSchemeOptions : AuthenticationSchemeOptions
{
    public Func<HttpContext, TestIdentity, Task<ClaimsPrincipal>>? CreatePrincipal { get; set; }
}
